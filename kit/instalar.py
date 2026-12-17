#!/usr/bin/env python3
"""Núcleo do instalador do kit MausBot (chamado por instalar.sh, instalar-mac.sh e instalar.ps1).

Faz, na pasta pessoal de quem roda (HOME no Linux e no Mac, USERPROFILE no Windows):
  1. lê o perfil.toml e troca os campos {{NOME}}, {{PROJETOS}}, {{HOME}}, {{FRENTES}}, {{FUSO}},
     {{IDIOMA}}, {{VAULT}}, {{CHEFE}} e {{SILENCIO}} nos arquivos de configuração;
  2. copia skills, AGENTS.md, warp-sessao, mcp-sync e a config MCP, hooks, ticktick e ciclo diário;
  3. cria os comandos em ~/.local/bin (no Windows, arquivos .cmd);
  4. define a compactação do Claude Code e configura os ganchos dos três terminais;
  5. cria as pastas do Lançador, do QA e o vault vazio (só se ainda não existirem);
  6. roda o mcp-sync;
  7. escreve os arquivos de agendamento com prefixo kit- (systemd, launchd ou Agendador de Tarefas).
     Quem liga o agendamento é o script de cada sistema, e só sem --sem-agendar.

Arquivo que já existe e mudaria ganha uma cópia ao lado (<arquivo>.antes-kit-<data>) antes.
Tudo o que foi escrito fica listado em ~/.config/kit-mausbot/instalado.json.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
from pathlib import Path

if sys.version_info < (3, 11):
    sys.exit("o kit precisa do Python 3.11 ou mais novo (para ler o perfil.toml)")
import tomllib  # noqa: E402

KIT = Path(__file__).resolve().parent          # a pasta kit/ do repositório
RAIZ = KIT.parent                              # a raiz do repositório (equipe.yaml, prompts/...)
HOME = Path.home()
CARIMBO = dt.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
CAMPOS = ("NOME", "PROJETOS", "HOME", "FRENTES", "FUSO", "IDIOMA", "VAULT", "CHEFE", "SILENCIO")
TEXTO = {".md", ".py", ".sh", ".ps1", ".json", ".toml", ".yaml", ".yml", ".html", ".txt", ""}

escritos: list[str] = []
avisos: list[str] = []
anteriores: dict[str, str] = {}


def assinatura(dest: Path) -> str:
    if dest.is_symlink():
        return "link:" + os.readlink(dest)
    if dest.is_file():
        return hashlib.sha256(dest.read_bytes()).hexdigest()
    return "pasta"


# ------------------------------------------------------------------ perfil

def caminho(s: str) -> Path:
    return Path(os.path.expanduser(os.path.expandvars(s)))


def juntar(itens: list[str]) -> str:
    itens = [str(x) for x in itens if str(x).strip()]
    if len(itens) <= 1:
        return "".join(itens)
    return ", ".join(itens[:-1]) + " e " + itens[-1]


def ler_perfil(arq: Path) -> tuple[dict, dict]:
    """(perfil cru, valores dos campos)."""
    try:
        p = tomllib.loads(arq.read_text(encoding="utf-8"))
    except FileNotFoundError:
        sys.exit(f"não achei {arq}. Copie perfil.exemplo.toml para perfil.toml e preencha (veja o texto de instalação).")
    except tomllib.TOMLDecodeError as e:
        sys.exit(f"{arq} tem um erro de digitação: {e}")
    dono, pastas, equipe = p.get("dono") or {}, p.get("pastas") or {}, p.get("equipe") or {}
    faltam = [c for c, v in [("dono.nome", dono.get("nome")), ("dono.fuso", dono.get("fuso")),
                             ("pastas.projetos", pastas.get("projetos"))] if not v]
    if faltam:
        sys.exit(f"faltam campos no perfil: {', '.join(faltam)}")
    vault = str(pastas.get("vault") or "")
    valores = {
        "NOME": str(dono["nome"]),
        "IDIOMA": str(dono.get("idioma") or "português do Brasil"),
        "FUSO": str(dono["fuso"]),
        "FRENTES": juntar(dono.get("frentes") or ["Trabalho", "Vida pessoal"]),
        "PROJETOS": caminho(str(pastas["projetos"])).as_posix(),
        "HOME": HOME.as_posix(),
        "VAULT": caminho(vault).as_posix() if vault else "",
        "CHEFE": str((p.get("chefe") or {}).get("nome") or equipe.get("chefe") or "Maestro"),
        "SILENCIO": str(dono.get("silencio") or "22:00–07:00"),
    }
    return p, valores


def render(texto: str, v: dict) -> str:
    for c in CAMPOS:
        texto = texto.replace("{{" + c + "}}", v[c])
    return texto


# ------------------------------------------------------------------ escrita com cópia de segurança

def guardar_antes(dest: Path) -> None:
    if str(dest) in escritos:  # escrito nesta mesma rodada: não é versão anterior de ninguém
        return
    if dest.exists() or dest.is_symlink():
        bak = dest.with_name(f"{dest.name}.antes-kit-{CARIMBO}")
        antes = anteriores.get(str(dest))
        motivo = "versão anterior"
        if antes and assinatura(dest) != antes:
            motivo = "sua edição local"
        elif not antes:
            motivo = "versão sem registro anterior"
        dest.rename(bak)
        aviso = f"guardei {motivo} em {bak}"
        print(aviso, file=sys.stderr)
        avisos.append(aviso)


def escrever(dest: Path, conteudo: bytes, executavel: bool = False) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.is_file() and not dest.is_symlink() and dest.read_bytes() == conteudo:
        escritos.append(str(dest))
        return
    guardar_antes(dest)
    dest.write_bytes(conteudo)
    if executavel and os.name != "nt":
        dest.chmod(dest.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    escritos.append(str(dest))


def copiar(origem: Path, dest: Path, v: dict, pular=("__pycache__", "tests", ".pytest_cache")) -> None:
    """Copia arquivo ou pasta, trocando os campos nos arquivos de texto."""
    arquivos = [origem] if origem.is_file() else sorted(p for p in origem.rglob("*") if p.is_file())
    for f in arquivos:
        rel = Path(f.name) if origem.is_file() else f.relative_to(origem)
        if any(parte in pular for parte in rel.parts) or f.suffix == ".pyc":
            continue
        alvo = dest if origem.is_file() else dest / rel
        dado = f.read_bytes()
        if f.suffix in TEXTO:
            try:
                dado = render(dado.decode("utf-8"), v).encode("utf-8")
            except UnicodeDecodeError:
                pass
        escrever(alvo, dado, executavel=os.access(f, os.X_OK) or f.suffix in (".py", ".sh") or f.name == "mcp-sync")


def escrever_json(dest: Path, dado) -> None:
    escrever(dest, (json.dumps(dado, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


def ler_json(arq: Path) -> dict:
    try:
        return json.loads(arq.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    except ValueError:
        sys.exit(f"{arq} não é JSON válido; corrija antes de instalar (o kit não sobrescreve config quebrada)")


# ------------------------------------------------------------------ partes

def python_exe() -> str:
    return Path(sys.executable).as_posix()


def comandos(sistema: str) -> dict[str, Path]:
    """nome do comando -> script instalado."""
    a = HOME / ".agents"
    return {
        "warp-sessao": a / "warp/bin/warp-sessao.py",
        "mcp-sync": a / "bin/mcp-sync",
        "ticktick-diario": a / "kit/ticktick/ticktick_diario.py",
        "ticktick-etapas": a / "kit/ticktick/ticktick_etapas.py",
        "ciclo-diario": a / "kit/ciclo/ciclo_diario.py",
        "ciclo-secretaria": a / "kit/ciclo/ciclo_secretaria.py",
        "kit-status": a / "kit/kit_status.py",
        "kit-gerar-equipe": KIT / "mausbot/gerar_equipe.py",
    }


def instalar_comandos(sistema: str, warp: bool = True) -> None:
    binp = HOME / ".local" / "bin"
    binp.mkdir(parents=True, exist_ok=True)
    for nome, alvo in comandos(sistema).items():
        if nome == "warp-sessao" and not warp:
            continue
        if sistema == "windows":
            escrever(binp / f"{nome}.cmd", f'@echo off\r\n"{Path(sys.executable)}" "{alvo}" %*\r\n'.encode("utf-8"))
            continue
        lnk = binp / nome
        if lnk.is_symlink() and os.readlink(lnk) == str(alvo):
            escritos.append(str(lnk))
            continue
        guardar_antes(lnk)
        lnk.symlink_to(alvo)
        escritos.append(str(lnk))
    no_path = [str(p) for p in os.environ.get("PATH", "").split(os.pathsep)]
    if str(binp) not in no_path:
        avisos.append(f"{binp} não está no PATH: acrescente para os comandos do kit funcionarem no terminal")


def ligar_skills(sistema: str) -> None:
    """Claude Code e agy usam as skills de ~/.agents, onde o Codex já as procura."""
    pastas = [HOME / ".claude/skills", HOME / ".gemini/skills"]
    for s in sorted((KIT / "skills").iterdir()):
        if not s.is_dir():
            continue
        origem = HOME / ".agents/skills" / s.name
        for pasta in pastas:
            dest = pasta / s.name
            dest.parent.mkdir(parents=True, exist_ok=True)
            if sistema == "windows":
                if not dest.is_symlink() and (dest / ".kit-mausbot").is_file():
                    shutil.rmtree(dest)
                elif dest.exists() or dest.is_symlink():
                    guardar_antes(dest)
                shutil.copytree(origem, dest, dirs_exist_ok=True)
                (dest / ".kit-mausbot").write_text("cópia do kit\n", encoding="utf-8")
            elif not (dest.is_symlink() and os.readlink(dest) == str(origem)):
                guardar_antes(dest)
                dest.symlink_to(origem, target_is_directory=True)
            escritos.append(str(dest))


def ligar_agents_md(sistema: str) -> None:
    """Cada terminal encontra as instruções compartilhadas pelo nome que espera."""
    claude_md = HOME / ".claude" / "CLAUDE.md"
    linha = "@~/.agents/AGENTS.md"
    atual = claude_md.read_text(encoding="utf-8") if claude_md.exists() else ""
    if linha not in atual:
        escrever(claude_md, ((atual.rstrip() + "\n\n") if atual.strip() else "").encode("utf-8") + (linha + "\n").encode())
    else:
        escritos.append(str(claude_md))
    origem = HOME / ".agents/AGENTS.md"
    for dest in (HOME / ".codex/AGENTS.md", HOME / ".gemini/GEMINI.md"):
        if sistema == "windows":
            escrever(dest, origem.read_bytes())
        else:
            if not (dest.is_symlink() and os.readlink(dest) == str(origem)):
                dest.parent.mkdir(parents=True, exist_ok=True)
                guardar_antes(dest)
                dest.symlink_to(origem)
            escritos.append(str(dest))


def cmd_hook(sistema: str, qual: str, programa: str = "") -> str:
    if sistema == "windows":
        if qual == "onde":
            ps = "onde-estamos-agy.ps1" if programa == "agy" else "onde-estamos.ps1"
            return f'powershell -NoProfile -ExecutionPolicy Bypass -File "{(HOME / ".agents/hooks" / ps).as_posix()}"'
        return f'"{(HOME / ".local/bin/ticktick-diario.cmd").as_posix()}" hook {programa}'
    if qual == "onde":
        sh = "onde-estamos-agy.sh" if programa == "agy" else "onde-estamos.sh"
        return (HOME / ".agents/hooks" / sh).as_posix()
    return f"{(HOME / '.local/bin/ticktick-diario').as_posix()} hook {programa}"


def e_do_kit(cmd: str) -> bool:
    return "/.agents/hooks/onde-estamos" in cmd or "ticktick-diario" in cmd


def mesclar_eventos(hooks: dict, novos: dict[str, list[dict]]) -> dict:
    """Tira as entradas antigas do kit (pelo comando) e põe as novas. O resto fica como estava."""
    for ev, grupos in list(hooks.items()):
        if not isinstance(grupos, list):
            continue
        limpos = []
        for g in grupos:
            if isinstance(g, dict) and "hooks" in g:
                hs = [h for h in g.get("hooks") or [] if not e_do_kit(str(h.get("command", "")))]
                if hs:
                    limpos.append({**g, "hooks": hs})
            elif not (isinstance(g, dict) and e_do_kit(str(g.get("command", "")))):
                limpos.append(g)
        hooks[ev] = limpos
    for ev, grupos in novos.items():
        hooks.setdefault(ev, []).extend(grupos)
    return {k: v for k, v in hooks.items() if v}


def configurar_claude(sistema: str, perfil: dict, sem_hooks: bool) -> None:
    arq = HOME / ".claude/settings.json"
    cfg = ler_json(arq)
    cfg["autoCompactWindow"] = 200000
    if not sem_hooks:
        inst = perfil.get("instalar") or {}
        novos = {}
        if inst.get("hooks", True):
            novos["SessionStart"] = [{"matcher": "startup|resume|clear", "hooks": [gancho(cmd_hook(sistema, "onde"))]}]
        if inst.get("ticktick", True):
            for ev in ("UserPromptSubmit", "PostToolUse", "PostToolUseFailure", "Stop"):
                novos[ev] = [{"matcher": "", "hooks": [gancho(cmd_hook(sistema, "tick", "claude"))]}]
        cfg["hooks"] = mesclar_eventos(cfg.get("hooks") or {}, novos)
    escrever_json(arq, cfg)


def gancho(cmd: str) -> dict:
    return {"type": "command", "command": cmd, "timeout": 5}


def ligar_hooks(sistema: str, perfil: dict) -> None:
    inst = perfil.get("instalar") or {}
    onde, tick = inst.get("hooks", True), inst.get("ticktick", True)

    # Codex (só se instalado)
    if (HOME / ".codex").is_dir() or shutil.which("codex"):
        novos = {}
        if onde:
            novos["SessionStart"] = [{"matcher": "", "hooks": [gancho(cmd_hook(sistema, "onde"))]}]
        if tick:
            for ev in ("UserPromptSubmit", "PostToolUse", "Stop"):
                novos[ev] = [{"matcher": "", "hooks": [gancho(cmd_hook(sistema, "tick", "codex"))]}]
        arq = HOME / ".codex" / "hooks.json"
        cfg = ler_json(arq)
        cfg["hooks"] = mesclar_eventos(cfg.get("hooks") or {}, novos)
        escrever_json(arq, cfg)
        avisos.append("Codex: na próxima sessão ele pede para confiar nos ganchos novos")
    else:
        avisos.append("Codex não instalado: ganchos dele pulados (rode o instalador de novo depois de instalar)")

    # agy (só se instalado): um grupo por nome
    if (HOME / ".gemini").is_dir() or shutil.which("agy"):
        arq = HOME / ".gemini" / "config" / "hooks.json"
        cfg = ler_json(arq)
        if onde:
            cfg["onde-estamos"] = {"SessionStart": [{"type": "command", "command": cmd_hook(sistema, "onde", "agy")}]}
        if tick:
            c = cmd_hook(sistema, "tick", "agy")
            cfg["ticktick-etapas"] = {"PostToolUse": [{"matcher": "", "hooks": [gancho(c)]}],
                                      "Stop": [{"type": "command", "command": c, "timeout": 5}]}
        escrever_json(arq, cfg)
    else:
        avisos.append("agy não instalado: ganchos dele pulados")


def mcp_windows(global_json: Path) -> None:
    """No Windows o Claude Code pede `cmd /c npx` para MCP por npx."""
    d = json.loads(global_json.read_text(encoding="utf-8"))
    for c in (d.get("mcpServers") or {}).values():
        if c.get("command") == "npx":
            c["command"], c["args"] = "cmd", ["/c", "npx", *c.get("args", [])]
    escrever_json(global_json, d)


def pastas_de_trabalho(v: dict, perfil: dict) -> None:
    inst = perfil.get("instalar") or {}
    projetos = Path(v["PROJETOS"])
    projetos.mkdir(parents=True, exist_ok=True)
    for chave, origem, dest in [("lancador", KIT / "lancador", projetos / "lancador"),
                                ("qa", KIT / "qa", projetos / "qa"),
                                ("vault", KIT / "vault", Path(v["VAULT"]) if v["VAULT"] else None)]:
        if not inst.get(chave, True) or dest is None:
            continue
        if dest.exists() and any(dest.iterdir()):
            avisos.append(f"{dest} já existe: não mexi")
            continue
        copiar(origem, dest, v)
        if chave == "lancador" and shutil.which("git") and not (dest / ".git").exists():
            # pasta de texto com git local, sem remoto (o Lançador faz commit a cada item marcado)
            subprocess.run(["git", "-c", "init.defaultBranch=main", "init", "-q", str(dest)], capture_output=True)
            subprocess.run(["git", "-C", str(dest), "add", "-A"], capture_output=True)
            r = subprocess.run(["git", "-C", str(dest), "commit", "-q", "-m", "Lançador do kit"], capture_output=True)
            if r.returncode != 0:
                avisos.append(f"{dest}: git sem nome e e-mail configurados; faça o primeiro commit depois")


def agendamentos(sistema: str, perfil: dict) -> list[str]:
    """Escreve os arquivos de agendamento kit-*. Devolve a lista de arquivos (o script do sistema liga)."""
    inst = perfil.get("instalar") or {}
    hora = str((perfil.get("ciclo") or {}).get("hora") or "06:15")
    if not re.fullmatch(r"\d{1,2}:\d{2}", hora):
        sys.exit(f"[ciclo].hora inválida: {hora!r} (use HH:MM)")
    hh, mm = (int(x) for x in hora.split(":"))
    py = python_exe()
    tarefas = []
    if inst.get("ciclo", True):
        tarefas.append(("kit-ciclo-diario", "Ciclo diário do kit: medição e lista do dia",
                        [str(comandos(sistema)["ciclo-diario"])]))
    feitos = []
    for nome, desc, argv in tarefas:
        if sistema == "linux":
            d = Path(os.environ.get("XDG_CONFIG_HOME") or HOME / ".config") / "systemd/user"
            exe = " ".join([py] + [f'"{a}"' if " " in a else a for a in argv])
            servico = (f"[Unit]\nDescription={desc}\n\n[Service]\nType=oneshot\nExecStart={exe}\n"
                       "Nice=10\nIOSchedulingClass=idle\nTimeoutStartSec=45min\n")
            gatilho = f"OnCalendar=*-*-* {hh:02d}:{mm:02d}:00\n# o computador nem sempre está ligado: roda ao ligar se perdeu o horário\nPersistent=true\n"
            timer = f"[Unit]\nDescription={desc}\n\n[Timer]\n{gatilho}\n[Install]\nWantedBy=timers.target\n"
            escrever(d / f"{nome}.service", servico.encode())
            escrever(d / f"{nome}.timer", timer.encode())
            feitos += [str(d / f"{nome}.service"), str(d / f"{nome}.timer")]
        elif sistema == "mac":
            d = HOME / "Library/LaunchAgents"
            logs = HOME / ".local/state/kit-mausbot"
            logs.mkdir(parents=True, exist_ok=True)
            args = "".join(f"\n    <string>{x}</string>" for x in [py] + argv)
            gat = (f"<key>StartCalendarInterval</key>\n  <dict><key>Hour</key><integer>{hh}</integer>"
                   f"<key>Minute</key><integer>{mm}</integer></dict>")
            plist = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>{nome}</string>
  <key>ProgramArguments</key>
  <array>{args}
  </array>
  {gat}
  <key>StandardOutPath</key>
  <string>{logs / (nome + '.log')}</string>
  <key>StandardErrorPath</key>
  <string>{logs / (nome + '.log')}</string>
  <key>ProcessType</key>
  <string>Background</string>
</dict>
</plist>
"""
            escrever(d / f"{nome}.plist", plist.encode())
            feitos.append(str(d / f"{nome}.plist"))
        else:  # windows: XML do Agendador de Tarefas (schtasks /Create /XML)
            d = HOME / ".config/kit-mausbot/agendamento"
            pyw = Path(sys.executable).with_name("pythonw.exe")
            exe = str(pyw if pyw.exists() else Path(sys.executable))
            inicio = f"{dt.date.today().isoformat()}T{hh:02d}:{mm:02d}:00"
            gat = (f"<CalendarTrigger><StartBoundary>{inicio}</StartBoundary><Enabled>true</Enabled>"
                   "<ScheduleByDay><DaysInterval>1</DaysInterval></ScheduleByDay></CalendarTrigger>")
            argumentos = " ".join(f'"{a}"' for a in argv)
            xml = f"""<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo><Description>{desc}</Description><URI>\\{nome}</URI></RegistrationInfo>
  <Triggers>{gat}</Triggers>
  <Principals><Principal id="Author"><LogonType>InteractiveToken</LogonType><RunLevel>LeastPrivilege</RunLevel></Principal></Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <StartWhenAvailable>true</StartWhenAvailable>
    <ExecutionTimeLimit>PT45M</ExecutionTimeLimit>
    <Enabled>true</Enabled>
  </Settings>
  <Actions Context="Author"><Exec><Command>{exe}</Command><Arguments>{argumentos.replace('&', '&amp;')}</Arguments></Exec></Actions>
</Task>
"""
            escrever(d / f"{nome}.xml", xml.encode("utf-16"))
            feitos.append(str(d / f"{nome}.xml"))
    return feitos


def rodar_mcp_sync() -> None:
    r = subprocess.run([sys.executable, str(HOME / ".agents/bin/mcp-sync")], capture_output=True, text=True,
                       timeout=180, encoding="utf-8", errors="replace")
    saida = (r.stdout + r.stderr).strip()
    print("mcp-sync:\n" + "\n".join("  " + ln for ln in saida.splitlines()))
    if r.returncode != 0:
        avisos.append(f"mcp-sync saiu com {r.returncode}")


# ------------------------------------------------------------------ main

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Núcleo do instalador do kit MausBot")
    ap.add_argument("--sistema", choices=["linux", "mac", "windows"], required=True)
    ap.add_argument("--perfil", default=str(RAIZ / "perfil.toml"))
    ap.add_argument("--sem-mcp-sync", action="store_true", help="não roda o mcp-sync no fim")
    ap.add_argument("--sem-hooks", action="store_true", help="não altera os ganchos do Claude, Codex e agy")
    a = ap.parse_args(argv)

    perfil, v = ler_perfil(Path(a.perfil).expanduser())
    inst = perfil.get("instalar") or {}
    cfg = HOME / ".config" / "kit-mausbot"
    anteriores.clear()
    anteriores.update(ler_json(cfg / "instalado.json").get("assinaturas", {}))
    print(f"Instalando o kit para {v['NOME']} em {HOME} ({a.sistema})")

    # perfil já com os campos trocados: é o que os scripts leem
    texto_perfil = Path(a.perfil).expanduser().read_text(encoding="utf-8")
    if not v["VAULT"]:  # sem vault: o diário que mora nele fica desligado (e não vira um caminho na raiz)
        texto_perfil = re.sub(r'"\{\{VAULT\}\}[^"]*"', '""', texto_perfil)
    escrever(cfg / "perfil.toml", render(texto_perfil, v).encode("utf-8"))
    for f in ("equipe.yaml", "automacoes.yaml"):
        copiar(RAIZ / f, cfg / f, v)
    copiar(RAIZ / "prompts", cfg / "prompts", v)
    copiar(KIT / "skills" / "TERCEIROS.md", cfg / "TERCEIROS.md", v)
    conhecer = KIT / "orquestrador/conhecer.md"
    respostas = cfg / "conhecer.md"
    if not (respostas.exists() or respostas.is_symlink()):
        if conhecer.is_file():
            copiar(conhecer, respostas, v)
        else:
            escrever(respostas, b"")

    copiar(KIT / "agents" / "AGENTS.md", HOME / ".agents" / "AGENTS.md", v)
    if inst.get("skills", True):
        for s in sorted((KIT / "skills").iterdir()):
            if s.is_dir():
                copiar(s, HOME / ".agents" / "skills" / s.name, v)
        ligar_skills(a.sistema)
        ligar_agents_md(a.sistema)
    if inst.get("warp", True):
        copiar(KIT / "warp", HOME / ".agents" / "warp", v)
    if inst.get("mcp", True):
        copiar(KIT / "bin" / "mcp-sync", HOME / ".agents" / "bin" / "mcp-sync", v)
        for f in ("global.json", "sync.json", "OPCIONAIS.md"):
            destino = HOME / ".agents" / "mcp" / f
            if f == "global.json" and a.sistema != "windows":
                atual = ler_json(destino)
                padrao = json.loads(render((KIT / "mcp" / f).read_text(encoding="utf-8"), v))
                padrao["mcpServers"].update(atual.pop("mcpServers", {}))
                escrever_json(destino, {**padrao, **atual})
            else:
                copiar(KIT / "mcp" / f, destino, v)
        if a.sistema == "windows":
            mcp_windows(HOME / ".agents" / "mcp" / "global.json")
    copiar(KIT / "hooks", HOME / ".agents" / "hooks", v)
    if inst.get("ticktick", True):
        copiar(KIT / "ticktick", HOME / ".agents" / "kit" / "ticktick", v)
    if inst.get("ciclo", True):
        copiar(KIT / "ciclo", HOME / ".agents" / "kit" / "ciclo", v)
    copiar(KIT / "kit_status.py", HOME / ".agents" / "kit" / "kit_status.py", v)
    instalar_comandos(a.sistema, warp=inst.get("warp", True))
    configurar_claude(a.sistema, perfil, a.sem_hooks)
    if not a.sem_hooks:
        ligar_hooks(a.sistema, perfil)
    pastas_de_trabalho(v, perfil)
    diario = str((perfil.get("diario") or {}).get("pasta") or "")
    if diario and not (not v["VAULT"] and "{{VAULT}}" in diario):
        pasta = caminho(render(diario, v))
        if not pasta.parent.is_dir():
            avisos.append(f"a pasta do diário ({pasta}) não tem a pasta-mãe; o diário fica desligado até ela existir")
    ag = agendamentos(a.sistema, perfil)
    if inst.get("mcp", True) and not a.sem_mcp_sync:
        rodar_mcp_sync()

    assinaturas = {p: assinatura(Path(p)) for p in escritos}
    (cfg / "instalado.json").write_text(json.dumps({"quando": CARIMBO, "sistema": a.sistema, "arquivos": escritos,
                                           "assinaturas": assinaturas, "agendamento": ag, "avisos": avisos}, ensure_ascii=False, indent=2) + "\n",
                                         encoding="utf-8")  # o manifesto muda a cada rodada: sem cópia
    print(f"\nPronto: {len(set(escritos))} arquivos. Lista em {cfg / 'instalado.json'}.")
    print("Agendamento escrito:\n" + "\n".join("  " + x for x in ag))
    if avisos:
        print("Avisos:\n" + "\n".join("  - " + x for x in avisos))
    return 0


if __name__ == "__main__":
    sys.exit(main())
