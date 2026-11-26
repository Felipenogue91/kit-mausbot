#!/usr/bin/env python3
"""ciclo-diario: a medição do dia (06:15), sem IA e sem depender de outro programa.

Mede os repositórios do perfil ([ciclo].projetos) e o que cada um declara em
docs/estado/projeto.toml, ordena as pendências e grava na pasta do dia
(~/.local/state/ciclo-diario/AAAA-MM-DD/, no fuso do perfil):

    status.json   rodando | ok | erro (o briefing das 07:00 olha este arquivo)
    medicao.json  tudo o que foi medido
    lista.json    as 3 a 5 pendências do dia, na ordem (a Secretária lê às 06:20)
    briefing.md   o texto que o Chief of Staff manda às 07:00, sem reescrever

O que a medição olha em cada repositório (git, só leitura):
    mudanças sem commit no checkout principal       -> incompleto
    commits sem push numa branch com upstream         -> incompleto
    worktree com mudanças ou com commits fora da base -> incompleto
    registro de worktree cuja pasta sumiu             -> incompleto
    repositório que não existe ou não é git           -> quebrado
    itens de precisa_para_avancar do projeto.toml     -> do zero (até a prova passar)

Uso:
    ciclo-diario                  mede e grava a pasta do dia
    ciclo-diario --agora          o mesmo (nome usado no prompt 4)
    ciclo-diario --pasta          só imprime a pasta do dia
    ciclo-diario --semana         acrescenta os números da semana (aos domingos entra sozinho)
Pausar: crie o arquivo ~/.local/state/ciclo-diario/PAUSADO.
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import subprocess
import sys
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402

ESTADO_ORDEM = {"quebrado": 0, "incompleto": 1, "do_zero": 2}
ESTADO_TXT = {"quebrado": "quebrado", "incompleto": "incompleto", "do_zero": "do zero"}
PROVAS = {"arquivo", "branch", "comando", "manual", "checagem"}
ARQUIVOS_PROJETO = ("projeto.toml", "projeto.json", "projeto.yaml", "projeto.yml")


# ------------------------------------------------------------------ git

def git(repo: Path, *args: str, timeout: int = 30) -> tuple[int, str]:
    try:
        r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True,
                           timeout=timeout, encoding="utf-8", errors="replace")
    except (OSError, subprocess.TimeoutExpired) as e:
        return 1, str(e)
    return r.returncode, r.stdout.strip()


def base_do_repo(repo: Path) -> str | None:
    for c in ("main", "master"):
        if git(repo, "rev-parse", "-q", "--verify", f"refs/heads/{c}")[0] == 0:
            return c
    return None


def pendencia(pid: str, projeto: str, titulo: str, estado: str, evidencia: str, agora: dt.datetime,
              desde: str | None = None, primeiro_passo: str | None = None, gera_receita: bool = False,
              pessoa_esperando: bool = False) -> dict:
    return {"id": pid, "projeto": projeto, "titulo": titulo, "estado": estado, "evidencia": evidencia,
            "medido_em": agora.isoformat(), "desde": desde, "gera_receita": gera_receita,
            "pessoa_esperando": pessoa_esperando, "primeiro_passo": primeiro_passo,
            "bloqueada_por": [], "sintomas": [], "destrava": []}


def proximo_passo(pasta: Path, branch: str | None = None) -> str | None:
    """Primeira linha útil de "## Próximo passo exato" no docs/estado da branch (ou no mais recente)."""
    d = pasta / "docs" / "estado"
    if not d.is_dir():
        return None
    arq = d / f"{(branch or '').replace('/', '-')}.md"
    if not (branch and arq.is_file()):
        mds = sorted(d.glob("*.md"), key=lambda f: f.stat().st_mtime, reverse=True)
        if not mds:
            return None
        arq = mds[0]
    partes = re.split(r"^## Próximo passo exato\s*$", arq.read_text(encoding="utf-8", errors="replace"),
                      flags=re.M)
    if len(partes) < 2:
        return None
    for ln in partes[1].splitlines():
        ln = ln.strip()
        if ln.startswith("#"):
            return None
        if ln:
            return re.sub(r"^(\d+\.|[-*])\s*", "", ln)[:300]
    return None


def medir_git(repo: Path, nome: str, agora: dt.datetime) -> list[dict]:
    """As pendências de git de um repositório (checkout principal e worktrees)."""
    out: list[dict] = []
    base = base_do_repo(repo)
    # mudanças sem commit no checkout principal
    _, st = git(repo, "status", "--porcelain")
    sujos = [ln for ln in st.splitlines() if ln.strip()]
    if sujos:
        _, br = git(repo, "branch", "--show-current")
        out.append(pendencia(f"git:{nome}:sujo", nome, f"{len(sujos)} arquivo(s) com mudança sem commit",
                             "incompleto", f"git status em {repo.name}: {len(sujos)} linha(s)", agora,
                             primeiro_passo=proximo_passo(repo, br) or "revisar as mudanças e fazer commit"))
    # commits sem push
    _, refs = git(repo, "for-each-ref", "--format=%(refname:short)\t%(upstream:short)\t%(upstream:track)",
                  "refs/heads")
    for ln in refs.splitlines():
        partes = ln.split("\t")
        if len(partes) < 3 or not partes[1]:
            continue
        br, up, track = partes
        m = re.search(r"ahead (\d+)", track)
        if not m:
            continue
        _, datas = git(repo, "log", f"{up}..{br}", "--format=%cI")
        desde = datas.splitlines()[-1] if datas else None
        out.append(pendencia(f"git:{nome}:push:{br}", nome, f"{m.group(1)} commit(s) sem push em {br}",
                             "incompleto", f"{br} está {m.group(1)} à frente de {up}", agora, desde=desde,
                             primeiro_passo=f"conferir e fazer push de {br} (push só com o seu ok)"))
    # worktrees
    _, wt = git(repo, "worktree", "list", "--porcelain")
    caminho, branch = None, None
    lista: list[tuple[str, str | None]] = []
    for ln in wt.splitlines() + [""]:
        if ln.startswith("worktree "):
            caminho, branch = ln[9:], None
        elif ln.startswith("branch "):
            branch = ln[7:].removeprefix("refs/heads/")
        elif not ln and caminho:
            lista.append((caminho, branch))
            caminho = None
    for caminho, branch in lista[1:]:  # o primeiro é o checkout principal
        p = Path(caminho)
        rotulo = f"{p.name} [{branch or 'HEAD solto'}]"
        if not p.is_dir():
            out.append(pendencia(f"git:{nome}:worktree-sumiu:{p.name}", nome,
                                 f"registro de worktree sem pasta: {p.name}", "incompleto",
                                 f"git worktree list aponta para {caminho}, que não existe", agora,
                                 primeiro_passo="git worktree prune (confira antes com --dry-run)"))
            continue
        _, st = git(p, "status", "--porcelain")
        frente = 0
        desde = None
        if base and branch and branch != base:
            _, cherry = git(repo, "cherry", base, branch)
            frente = sum(1 for c in cherry.splitlines() if c.startswith("+"))
            if frente:
                _, datas = git(repo, "log", f"{base}..{branch}", "--format=%cI")
                desde = datas.splitlines()[-1] if datas else None
        if st.strip() or frente:
            partes = []
            if frente:
                partes.append(f"{frente} commit(s) fora da {base}")
            if st.strip():
                partes.append("mudanças sem commit")
            out.append(pendencia(f"git:{nome}:worktree:{p.name}", nome, f"worktree {rotulo}: {', '.join(partes)}",
                                 "incompleto", f"{caminho}: {', '.join(partes)}", agora, desde=desde,
                                 primeiro_passo=proximo_passo(p, branch) or "terminar ou juntar na base (merge com o seu ok)"))
    return out


# ------------------------------------------------------------------ projeto.toml

def ler_projeto(repo: Path) -> tuple[dict | None, str | None]:
    """(projeto, erro). Sem arquivo: (None, None)."""
    for nome in ARQUIVOS_PROJETO:
        arq = repo / "docs" / "estado" / nome
        if arq.is_file():
            try:
                d = comum.ler_dados(arq)
            except Exception as e:
                return None, f"{nome} ilegível: {str(e)[:150]}"
            if not isinstance(d, dict) or not d.get("nome"):
                return None, f"{nome} fora do formato (falta o campo nome)"
            itens = d.get("precisa_para_avancar") or []
            for i, it in enumerate(itens):
                if not isinstance(it, dict) or not it.get("item") or not isinstance(it.get("prova"), dict):
                    return None, f"{nome}: item {i + 1} de precisa_para_avancar sem item ou prova"
            return d, None
    return None, None


def conferir_prova(prova: dict, repo: Path, medidas: set[str]) -> str:
    """ok | falta | nao_conferivel."""
    tipo = prova.get("tipo")
    if tipo == "arquivo":
        c = prova.get("caminho")
        if not c:
            return "nao_conferivel"
        p = comum.expandir(c)
        return "ok" if (p if p.is_absolute() else repo / c).exists() else "falta"
    if tipo == "branch":
        b = prova.get("branch")
        if not b:
            return "nao_conferivel"
        return "ok" if git(repo, "rev-parse", "--verify", "--quiet", f"refs/remotes/origin/{b}")[0] == 0 else "falta"
    if tipo == "comando":
        argv = prova.get("argv") or []
        if not argv:
            return "nao_conferivel"
        try:
            r = subprocess.run(argv, cwd=repo, capture_output=True, timeout=30)
        except (OSError, subprocess.TimeoutExpired):
            return "falta"
        return "ok" if r.returncode == 0 else "falta"
    if tipo == "manual":
        return "ok" if prova.get("feito_em") else "falta"
    if tipo == "checagem":
        chave = prova.get("chave")
        if not chave:
            return "nao_conferivel"
        return "falta" if chave in medidas else "ok"
    return "nao_conferivel"


# ------------------------------------------------------------------ medição

def medir(projetos: list[str], agora: dt.datetime) -> dict:
    avisos: list[str] = []
    nodes: dict[str, dict] = {}
    resolvidos: list[dict] = []
    lidos: list[dict] = []
    declarados: list[tuple[str, list[str], str]] = []
    nomes: dict[str, str] = {}
    for bruto in projetos:
        repo = comum.expandir(bruto)
        nome = repo.name
        if not repo.is_dir() or git(repo, "rev-parse", "--git-dir")[0] != 0:
            pid = f"repo:{nome}:faltando"
            nodes[pid] = pendencia(pid, nome, "repositório não existe ou não é git", "quebrado",
                                   f"{repo} não é um repositório git", agora,
                                   primeiro_passo="conferir o caminho em [ciclo].projetos do perfil")
            lidos.append({"nome": None, "repo": str(repo), "erro": "não é repositório git"})
            continue
        proj, erro = ler_projeto(repo)
        lidos.append({"nome": (proj or {}).get("nome") or nome, "repo": str(repo), "erro": erro})
        if proj and proj.get("estacionado"):
            continue
        nome_proj = (proj or {}).get("nome") or nome
        receita = bool((proj or {}).get("gera_receita_hoje"))
        for p in medir_git(repo, nome, agora):
            p["projeto"], p["gera_receita"] = nome_proj, receita
            nodes[p["id"]] = p
        if not proj:
            continue
        medidas = set(nodes)
        for it in proj.get("precisa_para_avancar") or []:
            prova = it["prova"]
            if prova.get("tipo") not in PROVAS:
                avisos.append(f"{nome_proj}: prova de \"{it['item']}\" tem tipo {prova.get('tipo')!r}, "
                              f"que o kit não confere (use {', '.join(sorted(PROVAS))})")
            res = conferir_prova(prova, repo, medidas)
            chave = prova.get("chave") if prova.get("tipo") == "checagem" else None
            pid = chave if chave and chave in nodes else f"item:{nome_proj}:{it['item']}"
            nomes[it["item"]] = pid
            if res == "ok":
                resolvidos.append({"id": pid, "projeto": nome_proj, "titulo": it["item"]})
                continue
            if res == "nao_conferivel":
                avisos.append(f"{nome_proj}: prova de \"{it['item']}\" não deu para conferir")
            if pid in nodes:
                n = nodes[pid]
                n["titulo"] = it["item"]
                n["pessoa_esperando"] = n["pessoa_esperando"] or bool(it.get("pessoa_esperando"))
                if it.get("primeiro_passo"):
                    n["primeiro_passo"] = it["primeiro_passo"]
            else:
                ev = ("declarado em projeto.toml; sem feito_em" if prova.get("tipo") == "manual"
                      else f"prova {prova.get('tipo')} falhou")
                nodes[pid] = pendencia(pid, nome_proj, it["item"], "do_zero", ev, agora, gera_receita=receita,
                                       pessoa_esperando=bool(it.get("pessoa_esperando")),
                                       primeiro_passo=it.get("primeiro_passo"))
            declarados.append((pid, list(it.get("depois_de") or []), nome_proj))
    for pid, depois, nome_proj in declarados:
        n = nodes.get(pid)
        if not n:
            continue
        for ref in depois:
            dep = nomes.get(ref)
            if not dep:
                avisos.append(f"{nome_proj}: \"{ref}\" em depois_de não existe")
                continue
            if dep in nodes and dep != pid and dep not in n["bloqueada_por"]:
                n["bloqueada_por"].append(dep)
    # o que cada pendência destrava (descendentes no grafo)
    filhos: dict[str, list[str]] = {}
    for n in nodes.values():
        for b in n["bloqueada_por"]:
            filhos.setdefault(b, []).append(n["id"])
    for n in nodes.values():
        vistos: set[str] = set()
        pilha = list(filhos.get(n["id"], []))
        while pilha:
            x = pilha.pop()
            if x in vistos or x == n["id"]:
                continue
            vistos.add(x)
            pilha.extend(filhos.get(x, []))
        n["destrava"] = sorted(vistos)
    return {"gerado_em": agora.isoformat(), "data": agora.date().isoformat(), "projetos": lidos,
            "pendencias": list(nodes.values()), "resolvidos": resolvidos, "avisos": avisos}


# ------------------------------------------------------------------ ordenação

def score(p: dict) -> int:
    return len(p["destrava"]) + len(p["sintomas"])


def hhmm(iso: str | None, tz: dt.tzinfo) -> str:
    if not iso:
        return "?"
    try:
        return dt.datetime.fromisoformat(iso).astimezone(tz).strftime("%d/%m %H:%M")
    except ValueError:
        return "?"


def ordenar(m: dict, agora: dt.datetime) -> dict:
    """Só o que pode começar hoje; ganha quem destrava mais; desempates; vaga reservada; 3 a 5."""
    tz = agora.tzinfo
    por_id = {p["id"]: p for p in m["pendencias"]}
    pode = [p for p in m["pendencias"] if all(b not in por_id for b in p["bloqueada_por"])]
    bloqueadas = [p for p in m["pendencias"] if p not in pode]
    ordem = sorted(pode, key=lambda p: (-score(p), ESTADO_ORDEM[p["estado"]], -int(p["gera_receita"]),
                                        p["desde"] or "9999"))
    reservada = next(iter(sorted((p for p in ordem if score(p) == 0 and p["pessoa_esperando"]),
                                 key=lambda p: p["desde"] or "9999")), None)
    topo = [p for p in ordem if p is not reservada][: 4 if reservada else 5]
    escolhidas = topo + ([reservada] if reservada else [])
    tarefas = []
    for i, p in enumerate(escolhidas, 1):
        n = score(p)
        nomes = p["sintomas"] + [por_id[d]["titulo"] if d in por_id else d for d in p["destrava"]]
        if p is reservada:
            motivo = f"posição reservada: pessoa esperando desde {hhmm(p['desde'], tz)}"
        elif n:
            motivo = f"destrava {n}: {'; '.join(nomes)}"
        else:
            motivo = (f"não destrava outra pendência; {ESTADO_TXT[p['estado']]}"
                      + (", projeto que gera receita" if p["gera_receita"] else ""))
        titulo = f"{'1ª' if i == 1 else i} · {p['projeto']} · {ESTADO_TXT[p['estado']]} · {p['titulo']}"[:200]
        desc = "\n".join([
            f"Projeto: {p['projeto']}",
            f"Estado: {ESTADO_TXT[p['estado']]}" + (f" desde {hhmm(p['desde'], tz)}" if p["desde"] else ""),
            f"Por que agora: {motivo}",
            f"Primeiro passo: {p['primeiro_passo'] or 'abrir a evidência abaixo'}",
            f"Evidência: {p['evidencia']} (medido {hhmm(p['medido_em'], tz)})",
            f"Pendência: {p['id']}"])
        tarefas.append({"posicao": i, "titulo": titulo, "prioridade": 5 if i == 1 else 0, "data": m["data"],
                        "tags": ["ciclo"], "descricao": desc, "pendencia_id": p["id"], "motivo": motivo})
    fora = [{"pendencia_id": p["id"], "titulo": f"{p['projeto']}: {p['titulo']}",
             "motivo": f"destrava {score(p)}, abaixo do corte" if score(p) else "não destrava outra pendência"}
            for p in ordem if p not in escolhidas]
    fora += [{"pendencia_id": p["id"], "titulo": f"{p['projeto']}: {p['titulo']}",
              "motivo": "bloqueada por: " + "; ".join(por_id[b]["titulo"] if b in por_id else b
                                                       for b in p["bloqueada_por"])} for p in bloqueadas]
    curta = len(tarefas) < 3
    return {"data": m["data"], "gerado_em": agora.isoformat(), "medicao_em": m["gerado_em"],
            "status": "curta" if curta else "ok",
            "aviso": f"só {len(tarefas)} pendência(s) valem hoje" if curta else None,
            "tarefas": tarefas, "fora": fora, "check_ins": []}


# ------------------------------------------------------------------ check-in de metas

DIAS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]  # weekday() do Python: segunda = 0
CADENCIA = re.compile(r"^(daily|weekly\s+(sun|mon|tue|wed|thu|fri|sat)|monthly\s+(\d{1,2}))\s+(\d{1,2}):(\d{2})$")


def ler_cadencia(spec: str) -> dict | None:
    """daily HH:MM | weekly <mon..sun> HH:MM | monthly <1-31> HH:MM (dia que falta vira o último do mês)."""
    m = CADENCIA.match(re.sub(r"\s+", " ", spec.strip().lower()))
    if not m:
        return None
    h, mi = int(m.group(4)), int(m.group(5))
    if h > 23 or mi > 59:
        return None
    if m.group(2):
        return {"tipo": "weekly", "dia": DIAS.index(m.group(2)), "hora": h, "minuto": mi}
    if m.group(3):
        d = int(m.group(3))
        return {"tipo": "monthly", "dia": d, "hora": h, "minuto": mi} if 1 <= d <= 31 else None
    return {"tipo": "daily", "hora": h, "minuto": mi}


def _ultimo_dia_do_mes(d: dt.date) -> int:
    prox = (d.replace(day=28) + dt.timedelta(days=4)).replace(day=1)
    return (prox - dt.timedelta(days=1)).day


def ultimo_vencido(c: dict, agora: dt.datetime) -> dt.datetime:
    """O último horário da cadência que já venceu (<= agora), no fuso de `agora`."""
    for i in range(63):
        d = (agora - dt.timedelta(days=i)).date()
        if c["tipo"] == "weekly" and d.weekday() != c["dia"]:
            continue
        if c["tipo"] == "monthly" and d.day != min(c["dia"], _ultimo_dia_do_mes(d)):
            continue
        t = dt.datetime(d.year, d.month, d.day, c["hora"], c["minuto"], tzinfo=agora.tzinfo)
        if t <= agora:
            return t
    raise ValueError("cadência sem horário nos últimos 62 dias")


def check_ins(candidatas: list[dict], estado: dict, agora: dt.datetime) -> tuple[list[dict], list[str], dict]:
    saida, avisos, ultimos = [], [], dict(estado.get("ultimos") or {})
    for c in candidatas:
        if c.get("estacionada"):
            continue
        cad = ler_cadencia(c["check_in"])
        if not cad:
            avisos.append(f"check-in de \"{c['nome']}\" fora da gramática: \"{c['check_in']}\"")
            continue
        venceu = ultimo_vencido(cad, agora)
        mostrado = ultimos.get(c["chave"])
        ja = mostrado is not None and dt.datetime.fromisoformat(mostrado) >= venceu
        hoje = ja and dt.datetime.fromisoformat(mostrado).astimezone(agora.tzinfo).date() == agora.date()
        if ja and not hoje:
            continue
        saida.append({"origem": c["origem"], "nome": c["nome"], "pergunta": c["pergunta"]})
        if not hoje:
            ultimos[c["chave"]] = agora.isoformat()
    return saida, avisos, {"ultimos": ultimos}


def candidatas(projetos_lidos: list[tuple[dict, Path]], metas_arq: str, avisos: list[str]) -> list[dict]:
    out = []
    for proj, _ in projetos_lidos:
        if proj.get("check_in"):
            nome = proj.get("frente") or proj["nome"]
            obj = str(proj.get("objetivo_atual") or "").strip().rstrip(".?!")
            out.append({"chave": f"projeto:{proj['nome']}", "origem": "projeto", "nome": nome,
                        "check_in": proj["check_in"], "estacionada": bool(proj.get("estacionado")),
                        "pergunta": f"Como está {nome}: {obj}?" if obj else f"Como está {nome}?"})
    if metas_arq:
        arq = comum.expandir(metas_arq)
        if not arq.is_file():
            avisos.append(f"metas pessoais: {arq} não existe; segui sem elas")
        else:
            try:
                metas = (comum.ler_dados(arq) or {}).get("metas") or []
            except Exception as e:
                avisos.append(f"metas pessoais: {str(e)[:200]}")
                metas = []
            for i, m in enumerate(metas, 1):
                if not isinstance(m, dict) or not m.get("meta") or not m.get("check_in"):
                    avisos.append(f"metas pessoais: a meta {i} está fora do formato (precisa de meta e check_in)")
                    continue
                meta = str(m["meta"]).strip().rstrip(".?!")
                out.append({"chave": f"pessoal:{m['meta']}", "origem": "pessoal", "nome": m["meta"],
                            "check_in": m["check_in"], "estacionada": bool(m.get("estacionada")),
                            "pergunta": m.get("pergunta") or f"Como está {meta}?"})
    return out


# ------------------------------------------------------------------ textos

def briefing(l: dict, m: dict, agora: dt.datetime) -> str:
    dia = "/".join(reversed(l["data"].split("-")[1:]))
    linhas = [f"Prioridades de {dia} · medição das {agora:%H:%M}", ""]
    for t in l["tarefas"]:
        linhas += [f"{'1ª ' if t['posicao'] == 1 else str(t['posicao']) + '   '}{' · '.join(t['titulo'].split(' · ')[1:])}",
                   f"    {t['motivo']}"]
    if not l["tarefas"]:
        linhas.append("Nenhuma pendência medida hoje.")
    if l["aviso"]:
        linhas += ["", f"Atenção: {l['aviso']}."]
    if l["check_ins"]:
        linhas += ["", "Check-in"] + [f"- {c['pergunta']}" for c in l["check_ins"]]
    if l["fora"]:
        linhas += ["", "Ficou de fora"] + [f"- {f['titulo']} ({f['motivo']})" for f in l["fora"][:5]]
        if len(l["fora"]) > 5:
            linhas.append(f"- e mais {len(l['fora']) - 5}")
    linhas += ["", "Saúde do ciclo",
               f"- {len(m['projetos'])} repositório(s) medidos; {len(m['pendencias'])} pendências; "
               f"{len(m['resolvidos'])} itens declarados já resolvidos."]
    linhas += [f"- {p['repo']}: {p['erro']}" for p in m["projetos"] if p["erro"]]
    linhas += [f"- {a}" for a in m["avisos"]]
    return "\n".join(linhas) + "\n"


def dias_anteriores(data: str, n: int) -> list[str]:
    d = dt.date.fromisoformat(data)
    return [(d - dt.timedelta(days=i)).isoformat() for i in range(1, n + 1)]


def bloco_semana(anteriores: list[dict], m: dict, agora: dt.datetime) -> str:
    hoje = {p["id"] for p in m["pendencias"]}
    vistas = {p["id"]: p for a in anteriores for p in a.get("pendencias", [])}
    sairam = [p for i, p in vistas.items() if i not in hoje]
    limite30 = (agora - dt.timedelta(days=30)).isoformat()
    linhas = ["", "Números da semana"]
    if not anteriores:
        linhas.append("- Sem medições dos 7 dias anteriores para comparar.")
    else:
        linhas += [f"- Concluídas (saíram da medição): {len(sairam)}"
                   + (f" (comparando com {len(anteriores)} de 7 dias)" if len(anteriores) < 7 else ""),
                   f"- Novas na semana: {sum(1 for p in m['pendencias'] if p['id'] not in vistas)}"]
    linhas += [f"- Abertas hoje: {len(m['pendencias'])}",
               f"- Bloqueadas por outra pendência: {sum(1 for p in m['pendencias'] if any(b in hoje for b in p['bloqueada_por']))}",
               f"- Paradas há mais de 30 dias: {sum(1 for p in m['pendencias'] if p['desde'] and p['desde'] < limite30)}"]
    linhas += [f"  ✓ {p['projeto']}: {p['titulo']}" for p in sairam[:5]]
    if len(sairam) > 5:
        linhas.append(f"  ✓ e mais {len(sairam) - 5}")
    return "\n".join(linhas) + "\n"


# ------------------------------------------------------------------ main

def rodar(semana: bool = False, agora: dt.datetime | None = None) -> tuple[Path, dict]:
    agora = agora or comum.agora()
    pasta = comum.pasta_do_dia(agora.date().isoformat())
    pasta.mkdir(parents=True, exist_ok=True)
    comum.gravar_json(pasta / "status.json", {"estado": "rodando", "inicio": agora.isoformat()})
    try:
        cfg = comum.perfil().get("ciclo") or {}
        brutos = cfg.get("projetos") or []
        if not isinstance(brutos, list):
            raise ValueError("[ciclo].projetos do perfil precisa ser uma lista, ex.: [\"~/projetos/site\"]")
        projetos = [str(p) for p in brutos]
        m = medir(projetos, agora)
        lidos = []
        for bruto in projetos:
            repo = comum.expandir(bruto)
            proj, _ = ler_projeto(repo) if repo.is_dir() else (None, None)
            if proj:
                lidos.append((proj, repo))
        l = ordenar(m, agora)
        estado_ci = comum.ler_json(comum.BASE / "check-ins.json", {}) or {}
        ci, avisos_ci, novo_ci = check_ins(candidatas(lidos, str(cfg.get("metas") or ""), m["avisos"]),
                                           estado_ci, agora)
        m["avisos"] += avisos_ci
        l["check_ins"] = ci
        texto = briefing(l, m, agora)
        if semana or agora.weekday() == 6:
            anteriores = [a for a in (comum.ler_json(comum.BASE / d / "medicao.json")
                                      for d in dias_anteriores(m["data"], 7)) if a]
            texto += bloco_semana(anteriores, m, agora)
        comum.gravar_json(pasta / "medicao.json", m)
        comum.gravar_json(pasta / "lista.json", l)
        (pasta / "briefing.md").write_text(texto, encoding="utf-8")
        if ci:
            comum.gravar_json(comum.BASE / "check-ins.json", novo_ci)
        st = {"estado": "ok", "inicio": agora.isoformat(), "fim": comum.agora().isoformat(),
              "tarefas": len(l["tarefas"]), "pendencias": len(m["pendencias"])}
        comum.gravar_json(pasta / "status.json", st)
        return pasta, st
    except Exception as e:
        st = {"estado": "erro", "inicio": agora.isoformat(), "fim": comum.agora().isoformat(),
              "erro": f"{type(e).__name__}: {str(e)[:300]}",
              "detalhe": traceback.format_exc(limit=4)}
        comum.gravar_json(pasta / "status.json", st)
        return pasta, st


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="ciclo-diario", description=__doc__.split("\n\n")[0])
    ap.add_argument("--agora", action="store_true", help="mede agora (o mesmo que sem opção)")
    ap.add_argument("--pasta", action="store_true", help="só imprime a pasta do dia")
    ap.add_argument("--semana", action="store_true", help="acrescenta os números da semana")
    a = ap.parse_args(argv)
    if a.pasta:
        print(comum.pasta_do_dia())
        return 0
    if (comum.BASE / "PAUSADO").exists():
        print(f"ciclo pausado ({comum.BASE / 'PAUSADO'})")
        return 0
    pasta, st = rodar(semana=a.semana)
    if st["estado"] != "ok":
        print(f"✖ ciclo: {st['erro']} ({pasta / 'status.json'})", file=sys.stderr)
        return 1
    print(f"{pasta}: {st['tarefas']} tarefa(s), {st['pendencias']} pendência(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
