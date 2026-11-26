#!/usr/bin/env python3
"""ciclo-secretaria: a trava da Secretária na organização da manhã (06:20).

Quem pensa é a Secretária (bot do MausBot); este script confere as regras:
- Cada tarefa mora na lista dela; o "Hoje" é a visão nativa do TickTick (tarefas com data de hoje).
- A IA só põe a data de hoje (com a etiqueta ia-hoje) em tarefas SEM data. Data que o dono pôs ou
  adiou não é tocada. Nada é apagado.
- Itens do Inbox vão para a lista certa; na dúvida ficam no Inbox.
- As pendências da medição das 06:15 viram tarefas (etiqueta ciclo) na lista do projeto, sem duplicar,
  e são concluídas quando a medição deixa de ver o problema.

As listas vêm de ~/.config/kit-mausbot/ticktick-listas.json (o prompt 4 do kit grava).

    ciclo-secretaria prompt [--ensaio]             imprime a PASTA do dia e o pedido de plano
    ciclo-secretaria validar PLANO.json [--ensaio] confere o plano, grava pendente.json e imprime as
                                                   operações aprovadas e como aplicar
    ciclo-secretaria conferir RESULTADO.json       confere o que foi aplicado e grava recibo.json
    ciclo-secretaria pasta                         só imprime a pasta do dia
Sem passo ("tudo"), roda sozinho chamando `claude -p` (planeja e aplica): serve de reserva.
--ensaio não escreve nada no TickTick.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402

LIMITE_HOJE = 5  # tarefas na visão Hoje (as do dono de hoje + as escolhidas pela IA)
MAX_CICLO_HOJE = 3
TAG_IA = "ia-hoje"
TAG_CICLO = "ciclo"
MODELO_PLANO = "sonnet"   # decidir o dia pede julgamento
MODELO_APLICAR = "haiku"  # aplicar operações já validadas é mecânico


class Listas:
    """As listas do TickTick e o papel de cada uma, lidas do ticktick-listas.json."""

    def __init__(self, dado: dict):
        ls = [x for x in dado.get("listas") or [] if x.get("nome") and x.get("id")]
        if not ls:
            raise ValueError("ticktick-listas.json sem listas (rode o prompt 4 do kit)")
        self.todas = ls
        self.por_nome = {x["nome"]: x for x in ls}
        self.inbox = next((x for x in ls if x.get("papel") == "inbox" or str(x["id"]).startswith("inbox")), None)
        self.aguardando = {x["nome"] for x in ls if x.get("papel") == "aguardando"}
        # lidas para o plano: inbox, frentes, débito e aguardando (destinos sem urgência não)
        self.lidas = {x["nome"]: x["id"] for x in ls if x.get("papel") in ("inbox", "frente", "debito", "aguardando")}
        self.destinos = {x["nome"]: x["id"] for x in ls if x is not self.inbox}
        self.candidatas_hoje = {x["nome"] for x in ls if x.get("candidata_hoje", x.get("papel") in
                                                         ("inbox", "frente", "debito"))}
        self.projeto_lista = dict(dado.get("projeto_lista") or {})
        padrao = dado.get("lista_padrao_ciclo")
        if padrao not in self.destinos:
            padrao = next((x["nome"] for x in ls if x.get("papel") == "debito"),
                          next((x["nome"] for x in ls if x.get("papel") == "frente"), None))
        if not padrao:
            raise ValueError("ticktick-listas.json sem lista para as pendências do ciclo (lista_padrao_ciclo)")
        self.padrao_ciclo = padrao

    def nome_do_id(self, pid: str) -> str:
        if str(pid).startswith("inbox"):
            return self.inbox["nome"] if self.inbox else "Inbox"
        return next((x["nome"] for x in self.todas if x["id"] == pid), str(pid))

    def lista_do_projeto(self, projeto: str) -> str:
        nome = self.projeto_lista.get(projeto)
        return nome if nome in self.destinos else self.padrao_ciclo


def carregar_listas() -> Listas:
    dado = comum.ler_json(comum.LISTAS, None)
    if dado is None:
        raise SystemExit(f"sem {comum.LISTAS}: rode o prompt 4 do kit (conectar o TickTick)")
    return Listas(dado)


def titulo_ciclo(t: dict) -> str:
    return re.sub(r"^\s*\d+ª?\s*·\s*", "", t["titulo"]).strip()


def chave_de(content: str | None) -> str | None:
    m = re.search(r"chave-ciclo:\s*(\S+)", content or "")
    return m.group(1) if m else None


def data_de(due: str | None) -> str | None:
    """dueDate do TickTick -> AAAA-MM-DD no fuso do perfil."""
    if not due:
        return None
    try:
        d = dt.datetime.fromisoformat(re.sub(r"([+-]\d\d)(\d\d)$", r"\1:\2", due.replace("Z", "+00:00")))
    except ValueError:
        return due[:10]
    if d.tzinfo is None:
        return d.date().isoformat()
    return d.astimezone(comum.fuso()).date().isoformat()


def due_de_hoje(hoje: str) -> str:
    """Meia-noite de hoje no fuso do perfil, no formato do TickTick (2026-11-26T00:00:00.000-0300)."""
    d = dt.datetime.fromisoformat(hoje).replace(tzinfo=comum.fuso())
    return f"{hoje}T00:00:00.000{d.strftime('%z') or '+0000'}"


def claude(prompt: str, tools: list[str], timeout_min: int, modelo: str) -> str:
    exe = shutil.which("claude")
    if not exe:
        raise RuntimeError("o comando claude não está no PATH")
    env = {**os.environ, "MAX_MCP_OUTPUT_TOKENS": "120000"}
    proibidas = [x for x in ("Bash", "Edit", "Write", "Read", "Glob", "Grep", "WebFetch", "WebSearch",
                             "NotebookEdit", "Task") if x not in tools]
    cmd = [exe, "-p", prompt, "--model", modelo, "--allowedTools", *tools,
           "--disallowedTools", *proibidas, "--output-format", "text"]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout_min * 60, env=env)
    if r.returncode != 0:
        raise RuntimeError(f"claude saiu com {r.returncode}: {(r.stdout + r.stderr)[-500:]}")
    return r.stdout


def ultimo_json(out: str) -> dict:
    """O último objeto JSON válido do texto."""
    dec = json.JSONDecoder()
    achado, i = None, 0
    while True:
        i = out.find("{", i)
        if i < 0:
            break
        try:
            obj, fim = dec.raw_decode(out, i)
            if isinstance(obj, dict):
                achado = obj
            i = fim
        except ValueError:
            i += 1
    if achado is None:
        raise ValueError(f"resposta sem JSON: {out[-300:]}")
    return achado


def datas_ia_anteriores() -> dict[str, set[str]]:
    """Datas que a IA já pôs em cada tarefa (inclui o recibo de hoje: rodar de novo não toma a data da IA
    como sendo do dono)."""
    datas: dict[str, set[str]] = {}
    for f in sorted(comum.BASE.glob("*/recibo.json")):
        r = comum.ler_json(f, {}) or {}
        for tid, d in (r.get("datas_ia") or {}).items():
            datas.setdefault(tid, set()).add(d)
    return datas


PROMPT_PLANO = """Você é a secretária da manhã de {nome} no TickTick. Hoje é {hoje}. Neste passo você SÓ LÊ e propõe um plano: não altere nada.

1. Leia, com get_project_with_undone_tasks, cada uma destas listas (nome: projectId): {listas}. Se uma lista vier grande demais e o resultado for salvo em arquivo, abra esse arquivo com Read (em partes, se preciso) e leia a lista inteira.
2. Responda com UM JSON numa linha, sem texto antes ou depois, neste formato:
{{"tarefas":[{{"id":..,"projectId":..,"lista":"<nome da lista>","title":..,"dueDate":<ou null>,"tags":[..],"priority":..,"chave":<valor depois de "chave-ciclo:" no conteúdo, ou null>}}],
 "mover":[{{"id":..,"para":"<nome de destino>","motivo":".."}}],
 "hoje":[{{"ref":"<id da tarefa, ou ciclo:N para a pendência N da medição que ainda não é tarefa>","motivo":".."}}],
 "resumo":"<1 frase>"}}

Regras do plano:
- "tarefas": liste TODAS as tarefas abertas lidas que tenham data (dueDate), ou alguma etiqueta, ou chave-ciclo, ou que você citar em "mover" ou "hoje". As outras pode omitir.
- "mover": só tarefas que estão no Inbox. Destinos permitidos: {destinos}. Na dúvida, não mova. O que vai em cada uma: {descricoes}.
- "hoje": no máximo {vagas} itens, em ordem. Só podem entrar tarefas SEM data, ou tarefas com a etiqueta ia-hoje e data anterior ou igual a hoje, ou pendências da medição (ciclo:N). Nunca escolha tarefa de {aguardando}. Ordem de urgência: (1) prazo vencendo ou vencido escrito no texto; (2) dinheiro esperando: cliente, proposta ou pagamento sem resposta; (3) a pendência ciclo:1, se for "quebrado"; (4) o que está parado há mais tempo ou tem prioridade alta. No máximo {max_ciclo} itens da medição (ciclo:N ou tarefas com etiqueta ciclo); deixe as outras vagas para tarefas das listas de {nome} quando houver alguma razoável. Uma pendência da medição que já existe como tarefa (mesma chave) deve ser referida pelo id da tarefa, não por ciclo:N.

Pendências da medição hoje (N: título | chave | motivo):
{pendencias}
"""

PROMPT_APLICAR = """Você executa operações prontas no TickTick. Não decida nada, não invente nada, não toque em nenhuma outra tarefa.
Execute, na ordem, cada operação desta lista JSON (op = criar | mover | atualizar | concluir):
{ops}
- criar: create_task com task = o campo "task" exatamente como está.
- mover: move_task com moves=[{{"taskId":id,"fromProjectId":de,"toProjectId":para}}].
- atualizar: update_task com task_id=id e task = o campo "task" exatamente como está (inclui projectId).
- concluir: complete_task com o projectId e o id.
Depois, para CADA tarefa tocada (inclusive as criadas, pelo id novo), chame get_task_by_id e responda SÓ com um JSON numa linha:
{{"resultados":[{{"n":<índice da operação, a partir de 0>,"op":..,"id":..,"ok":true|false,"erro":<ou null>}}],"depois":[{{"id":..,"projectId":..,"title":..,"dueDate":..,"tags":[..],"status":..}}]}}
"""


def carregar_dia(hoje: str) -> tuple[Path, dict | None, str]:
    """Pasta do dia, lista da medição (ou None) e o motivo quando não há o que fazer."""
    pasta = comum.pasta_do_dia(hoje)
    if (comum.BASE / "PAUSADO").exists():
        return pasta, None, f"ciclo pausado ({comum.BASE / 'PAUSADO'})"
    st = comum.ler_json(pasta / "status.json", {}) or {}
    if st.get("estado") == "erro":
        return pasta, None, f"medição com erro: {st.get('erro')}"
    lista_path = pasta / "lista.json"
    if not lista_path.exists():
        return pasta, None, f"sem {lista_path}"
    return pasta, json.loads(lista_path.read_text(encoding="utf-8")), ""


def prompt_plano(hoje: str, lista: dict, L: Listas) -> str:
    pend = "\n".join(f"ciclo:{i + 1}: {titulo_ciclo(t)} | {t['pendencia_id']} | {t.get('motivo', '')[:160]}"
                     for i, t in enumerate(lista["tarefas"])) or "(nenhuma)"
    nome = (comum.perfil().get("dono") or {}).get("nome") or "o dono"
    return PROMPT_PLANO.format(
        nome=nome, hoje=hoje, vagas=LIMITE_HOJE, max_ciclo=MAX_CICLO_HOJE, pendencias=pend,
        listas="; ".join(f"{k}: {v}" for k, v in L.lidas.items()), destinos=", ".join(L.destinos),
        descricoes="; ".join(f"{x['nome']} = {x['descricao']}" for x in L.todas if x.get("descricao")) or "(sem descrição)",
        aguardando=", ".join(f'"{a}"' for a in sorted(L.aguardando)) or "aguardando")


def compilar(hoje: str, pasta: Path, lista: dict, plano: dict, L: Listas, ensaio: bool) -> dict:
    """Valida o plano da IA contra as regras e devolve o estado com as operações exatas."""
    pend = lista["tarefas"]
    ativos = {t["pendencia_id"] for t in pend} | {t["pendencia_id"] for t in lista.get("fora", [])}
    datas_ia = datas_ia_anteriores()
    avisos: list[str] = []
    tarefas = {t["id"]: t for t in plano.get("tarefas", []) if t.get("id")}
    for t in tarefas.values():  # a lista vem do projectId, não do texto da IA
        t["lista"] = L.nome_do_id(str(t.get("projectId") or ""))
    inbox_pid = next((t["projectId"] for t in tarefas.values() if str(t.get("projectId", "")).startswith("inbox")
                      or (L.inbox and t.get("projectId") == L.inbox["id"])), None)
    por_chave = {t["chave"]: t for t in tarefas.values() if t.get("chave")}
    ops: list[dict] = []
    recibo_hoje = comum.ler_json(pasta / "recibo.json", {}) or {}
    datas_hoje: dict[str, str] = dict(recibo_hoje.get("datas_ia") or {})
    due_hoje = due_de_hoje(hoje)
    tz = comum.fuso_nome() or "UTC"

    # 1. medição: conclui o que não é mais medido; cria o que falta
    for chave, t in por_chave.items():
        if TAG_CICLO in (t.get("tags") or []) and chave not in ativos:
            ops.append({"op": "concluir", "id": t["id"], "projectId": t["projectId"], "title": t.get("title"),
                        "motivo": "a medição não vê mais esse problema"})
    novas: dict[str, int] = {}
    for i, t in enumerate(pend):
        if t["pendencia_id"] in por_chave:
            continue
        projeto = t["pendencia_id"].split(":")[1] if ":" in t["pendencia_id"] else t["pendencia_id"]
        nome_lista = L.lista_do_projeto(projeto)
        novas[f"ciclo:{i + 1}"] = len(ops)
        ops.append({"op": "criar", "ref": f"ciclo:{i + 1}", "task": {
            "projectId": L.destinos[nome_lista], "title": titulo_ciclo(t),
            "content": f"{t.get('descricao', '')}\n\nchave-ciclo: {t['pendencia_id']}",
            "priority": t.get("prioridade", 0), "tags": [TAG_CICLO]}})

    # 2. triagem do Inbox
    for m in plano.get("mover", []):
        t = tarefas.get(m.get("id"))
        if not t or t.get("projectId") != inbox_pid or inbox_pid is None:
            avisos.append(f"mover ignorado (não é do Inbox): {m.get('id')}")
            continue
        if m.get("para") not in L.destinos:
            avisos.append(f"mover ignorado (destino inválido {m.get('para')!r}): {t.get('title')}")
            continue
        ops.append({"op": "mover", "id": t["id"], "de": t["projectId"], "para": L.destinos[m["para"]],
                    "title": t.get("title"), "lista": m["para"], "motivo": m.get("motivo")})
        t["projectId"], t["lista"] = L.destinos[m["para"]], m["para"]

    # 3. tarefas com ia-hoje: as que o dono re-datou passam a ser dele; sobras de dias anteriores
    sobras: dict[str, dict] = {}
    seus_hoje = []
    for t in tarefas.values():
        tags = t.get("tags") or []
        d = data_de(t.get("dueDate"))
        if t.get("lista") in L.aguardando:
            continue
        if TAG_IA in tags and d and d not in datas_ia.get(t["id"], set()):
            ops.append({"op": "atualizar", "id": t["id"], "title": t.get("title"), "motivo": "você mudou a data",
                        "task": {"projectId": t["projectId"], "tags": [x for x in tags if x != TAG_IA]}})
            if d == hoje:
                seus_hoje.append(t)
            continue
        if TAG_IA in tags and d and d < hoje:
            sobras[t["id"]] = t
        elif d == hoje and TAG_IA not in tags:
            seus_hoje.append(t)

    # 4. escolhidas para hoje
    ja_ia_hoje = [t for t in tarefas.values() if TAG_IA in (t.get("tags") or []) and data_de(t.get("dueDate")) == hoje
                  and data_de(t.get("dueDate")) in datas_ia.get(t["id"], set())]
    vagas = max(0, LIMITE_HOJE - len(seus_hoje) - len(ja_ia_hoje))
    escolhidas: list[dict] = []
    n_ciclo = sum(1 for t in ja_ia_hoje if TAG_CICLO in (t.get("tags") or []))
    for h in plano.get("hoje", []):
        if len(escolhidas) >= vagas:
            break
        ref = str(h.get("ref", ""))
        if ref in novas:
            if n_ciclo >= MAX_CICLO_HOJE:
                continue
            op = ops[novas[ref]]
            op["task"].update({"dueDate": due_hoje, "isAllDay": True, "timeZone": tz, "tags": [TAG_CICLO, TAG_IA]})
            op["hoje"] = h.get("motivo") or "escolhida para hoje"
            escolhidas.append({"ref": ref, "title": op["task"]["title"], "motivo": h.get("motivo")})
            n_ciclo += 1
            continue
        t = tarefas.get(ref)
        if not t:
            avisos.append(f"hoje ignorado (tarefa desconhecida): {ref}")
            continue
        tags = t.get("tags") or []
        d = data_de(t.get("dueDate"))
        if t.get("lista") in L.aguardando or t.get("lista") not in L.candidatas_hoje:
            avisos.append(f"hoje ignorado (lista não permitida): {t.get('title')}")
            continue
        if d and not (TAG_IA in tags and d <= hoje and t["id"] in sobras):
            avisos.append(f"hoje ignorado (tem data sua): {t.get('title')}")
            continue
        if any(e.get("id") == t["id"] for e in escolhidas):
            continue
        if TAG_CICLO in tags:
            if n_ciclo >= MAX_CICLO_HOJE:
                continue
            n_ciclo += 1
        ops.append({"op": "atualizar", "id": t["id"], "title": t.get("title"), "hoje": h.get("motivo") or "escolhida para hoje",
                    "task": {"projectId": t["projectId"], "dueDate": due_hoje, "isAllDay": True, "timeZone": tz,
                             "tags": sorted(set(tags) | {TAG_IA})}})
        escolhidas.append({"id": t["id"], "title": t.get("title"), "motivo": h.get("motivo")})
        sobras.pop(t["id"], None)

    # 5. sobras não escolhidas de novo: tira a data e a etiqueta (voltam a ser candidatas)
    for t in sobras.values():
        ops.append({"op": "atualizar", "id": t["id"], "title": t.get("title"), "motivo": "não entrou hoje",
                    "task": {"projectId": t["projectId"], "dueDate": None,
                             "tags": [x for x in (t.get("tags") or []) if x != TAG_IA]}})

    # trava: nada apaga; só move o que está no Inbox
    for o in ops:
        if o["op"] not in ("criar", "mover", "atualizar", "concluir"):
            raise AssertionError(f"operação proibida: {o}")
        if o["op"] == "mover" and o["de"] != inbox_pid:
            raise AssertionError(f"mover fora do Inbox: {o}")

    resumo = {"data": hoje, "por": "ciclo_secretaria.py", "ensaio": ensaio, "plano_resumo": plano.get("resumo"),
              "seus_hoje": [t.get("title") for t in seus_hoje], "ja_ia_hoje": [t.get("title") for t in ja_ia_hoje],
              "vagas": vagas, "hoje": escolhidas, "operacoes": ops, "avisos": avisos}
    exec_ops = [{k: v for k, v in o.items() if k not in ("title", "motivo", "hoje", "lista", "ref")} for o in ops]
    return {"resumo": resumo, "ops": ops, "exec_ops": exec_ops, "escolhidas": escolhidas, "novas": novas,
            "datas_hoje": datas_hoje}


def conferir(hoje: str, estado: dict, r: dict) -> dict:
    """Confere o que foi aplicado (resultados + leitura de volta) e monta o recibo."""
    ops, escolhidas, novas = estado["ops"], estado["escolhidas"], estado["novas"]
    datas_hoje = dict(estado["datas_hoje"])
    erros: list[str] = []
    resultados = r.get("resultados", []) if ops else []
    depois = r.get("depois", []) if ops else []
    if ops:
        if len(resultados) != len(ops):
            erros.append(f"{len(resultados)} resultados para {len(ops)} operações")
        erros += [f"op {x.get('n')} ({x.get('op')}): {x.get('erro')}" for x in resultados if not x.get("ok")]
        por_id = {x.get("id"): x for x in depois}
        for i, o in enumerate(ops):
            res = next((x for x in resultados if x.get("n") == i), None)
            tid = o.get("id") or (res or {}).get("id")
            if o["op"] == "criar" and res and res.get("id"):
                o["id"] = res["id"]
            if "hoje" in o:  # escolhida para hoje: confere a data e a etiqueta
                t = por_id.get(tid)
                if not t or data_de(t.get("dueDate")) != hoje or TAG_IA not in (t.get("tags") or []):
                    erros.append(f"não ficou para hoje: {o.get('title') or o.get('task', {}).get('title')}")
                else:
                    datas_hoje[tid] = hoje
            if o["op"] == "mover":
                t = por_id.get(tid)
                if not t or t.get("projectId") != o["para"]:
                    erros.append(f"não foi movida: {o.get('title')}")
        for e in escolhidas:
            if e.get("ref") and not e.get("id"):
                e["id"] = ops[novas[e["ref"]]].get("id")
    return {**estado["resumo"], "hoje": escolhidas, "operacoes": ops,
            "escrito_em": dt.datetime.now(dt.timezone.utc).isoformat(), "datas_ia": datas_hoje,
            "criadas": [{"id": o.get("id"), "title": o["task"]["title"]} for o in ops if o["op"] == "criar"],
            "resultados": resultados, "depois": depois, "conferencia": "ok" if not erros else "; ".join(erros)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="ciclo-secretaria", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("passo", nargs="?", default="tudo", choices=["tudo", "prompt", "validar", "conferir", "pasta"])
    ap.add_argument("arquivo", nargs="?", help="validar: plano JSON; conferir: resultado JSON")
    ap.add_argument("--ensaio", action="store_true", help="só planeja e valida; não escreve no TickTick")
    ap.add_argument("--dia", help="AAAA-MM-DD (padrão: hoje no fuso do perfil)")
    a = ap.parse_args(argv)

    hoje = a.dia or comum.hoje()
    pasta, lista, motivo = carregar_dia(hoje)
    if a.passo == "pasta":
        print(pasta)
        return 0
    recibo_path = pasta / ("plano-ensaio.json" if a.ensaio else "recibo.json")
    if lista is None:
        print(motivo, file=sys.stderr if motivo.startswith("sem ") else sys.stdout)
        return 1 if motivo.startswith("sem ") else 0
    if not a.ensaio and a.passo != "conferir" and recibo_path.exists():
        print(f"já feito hoje ({recibo_path})")
        return 0
    L = carregar_listas()

    if a.passo == "prompt":
        print(f"PASTA: {pasta}")
        print(prompt_plano(hoje, lista, L))
        return 0

    if a.passo == "conferir":
        estado_path = pasta / "pendente.json"
        if not estado_path.exists():
            print(f"sem {estado_path}: rode validar antes", file=sys.stderr)
            return 1
        estado = json.loads(estado_path.read_text(encoding="utf-8"))
        recibo = conferir(hoje, estado, ultimo_json(Path(a.arquivo).read_text(encoding="utf-8")))
        comum.gravar_json(recibo_path, recibo)
        estado_path.unlink()
        print(f"recibo: {recibo_path} ({recibo['conferencia']})")
        return 0 if recibo["conferencia"] == "ok" else 1

    if a.passo == "validar":
        plano = ultimo_json(Path(a.arquivo).read_text(encoding="utf-8"))
    else:
        plano = ultimo_json(claude(prompt_plano(hoje, lista, L),
                                   ["mcp__ticktick__get_project_with_undone_tasks", "Read"], 15, MODELO_PLANO))
    comum.gravar_json(pasta / "plano-ia.json", plano)
    estado = compilar(hoje, pasta, lista, plano, L, a.ensaio)
    resumo, ops = estado["resumo"], estado["ops"]

    if a.ensaio:
        comum.gravar_json(recibo_path, resumo)
        print(f"ensaio: {recibo_path} ({len(ops)} operações, {len(resumo['hoje'])} para hoje, "
              f"{len(resumo['avisos'])} avisos)")
        return 0

    if a.passo == "validar":
        comum.gravar_json(pasta / "pendente.json", estado)
        print(json.dumps({"operacoes": estado["exec_ops"],
                          "como_aplicar": PROMPT_APLICAR.split("{ops}")[1].replace("{{", "{").replace("}}", "}")},
                         ensure_ascii=False))
        return 0

    r = {}
    if ops:
        r = ultimo_json(claude(PROMPT_APLICAR.format(ops=json.dumps(estado["exec_ops"], ensure_ascii=False)), [
            "mcp__ticktick__create_task", "mcp__ticktick__move_task", "mcp__ticktick__update_task",
            "mcp__ticktick__complete_task", "mcp__ticktick__get_task_by_id"], 20, MODELO_APLICAR))
    recibo = conferir(hoje, estado, r)
    comum.gravar_json(recibo_path, recibo)
    print(f"recibo: {recibo_path} ({recibo['conferencia']})")
    return 0 if recibo["conferencia"] == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())
