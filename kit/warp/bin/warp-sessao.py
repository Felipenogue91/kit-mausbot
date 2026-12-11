#!/usr/bin/env python3
"""Abre tarefas de agente no Warp, em abas do MausBot (Linux, Mac e Windows).

Uma tarefa = uma janela com um grupo de abas (uma por etapa).
A primeira abertura usa Launch Configuration. As etapas seguintes usam Tab Config
se a janela da tarefa estiver visível pelo título, ou uma janela nova com o mesmo grupo.
O lançador não envia teclas ao Warp.

Uma tarefa = uma pasta em ~/Workspace/runs/<data>-<slug>/:
  <n>-<etapa>/BRIEFING.md   escrito pelo MausBot; a aba da etapa espera ele existir e então roda o agente
  <n>-<etapa>/RESULTADO.md  escrito pelo agente no fim: o único arquivo que o MausBot lê
  <n>-<etapa>/PRONTO        criado pelo agente por último; primeira linha "ok" ou "bloqueado"

Uso:
  warp-sessao abrir --grupo "Refatoração X" --pasta DIR [--etapas pesquisa,analise,plano]
                    [--briefing ARQ] [--modelo MODELO] [--esforco low|medium|high|xhigh|max]
                    [--cli claude|codex|agy] [--modo plan|auto|accept-edits]
                    [--advisor opus|fable|sonnet|ID]
                    [--sem-confirmacao | --com-confirmacao] [--cor COR]   imprime a pasta da tarefa
  warp-sessao etapa RUN NOME [--briefing ARQ] [--modelo M] [--esforco E] [--cli C] [--advisor A|off]
  warp-sessao liberar RUN ETAPA --briefing ARQ                ETAPA = número (2) ou nome (plano)
  warp-sessao reabrir RUN ETAPA [--simular]
  warp-sessao tempo --briefing ARQ [--modelo M] [--cli C]
  warp-sessao teste                                           2 tarefas de mentira, não gasta sessão

  MODELO: fable|opus|sonnet|haiku (Claude Code), astra|sol (Codex), neon|hydrogen|carbon|orquestrador
  (agy) ou o id completo. Como escrever o briefing para cada modelo: skill ~/.agents/skills/prompt-por-modelo.
  --advisor só no Claude Code; quando ligar e qual: skill ~/.agents/skills/advisor-por-tarefa.
"""
from __future__ import annotations

import argparse
import base64
import errno
import contextlib
import datetime as dt
import json
import os
import re
import subprocess
import sys
import statistics
import tempfile
import tomllib
import uuid
import time
import unicodedata
import urllib.parse
from pathlib import Path

try:
    import fcntl
    msvcrt = None
except ImportError:  # Windows
    fcntl = None
    import msvcrt

SISTEMA = {"linux": "linux", "darwin": "mac", "win32": "windows"}.get(sys.platform, "linux")
HOME = Path.home()
RUNS = HOME / "Workspace" / "runs"


def pasta_dados_warp() -> Path:
    """Onde o Warp lê launch_configurations e tab_configs (docs.warp.dev/terminal/settings/file-locations)."""
    if SISTEMA == "mac":
        return HOME / ".warp"
    if SISTEMA == "windows":
        return Path(os.environ.get("APPDATA", HOME / "AppData/Roaming")) / "warp" / "Warp" / "data"
    return Path(os.environ.get("XDG_DATA_HOME", HOME / ".local" / "share")) / "warp-terminal"


DATA = Path(os.environ.get("WARP_SESSAO_DADOS", pasta_dados_warp()))
LAUNCH_DIR = DATA / "launch_configurations"
TAB_DIR = DATA / "tab_configs"
ESTADO = HOME / ".local" / "state" / "mausbot-warp"
PREFIXO = "mausbot-"
MODELOS = {  # apelido -> (cli, id). Ids conferidos em 2026-11-23 (claude --help, ~/.codex/models_cache.json, agy models)
    "fable": ("claude", "claude-fable-5-2"),
    "opus": ("claude", "claude-opus-5-5"),
    "sonnet": ("claude", "claude-sonnet-5-5"),
    "haiku": ("claude", "claude-haiku-5-5"),
    "astra": ("codex", "gpt-6.2-astra"),
    "sol": ("codex", "gpt-6.2-sol"),
    "neon": ("agy", "gemini-4-neon"),
    "hydrogen": ("agy", "gemini-4-hydrogen"),
    "carbon": ("agy", "gemini-4-carbon"),
    "orquestrador": ("agy", "gemini-pro-orchestrator-neon"),
}
ESFORCOS = ["low", "medium", "high", "xhigh", "max"]
# no agy o esforço vai no id do modelo (gemini-4-neon-high); teto e padrão por modelo (agy models, 2026-11-23)
AGY_ESFORCO = {"gemini-4-neon": ("xhigh", "high"), "gemini-4-hydrogen": ("xhigh", "high"),
               "gemini-4-carbon": ("high", "medium")}
# advisor (Claude Code): mesmo nível ou acima do principal; Haiku nunca aconselha; o Fable só aceita o Fable
NIVEL = {"haiku": 0, "sonnet": 1, "opus": 2, "fable": 3}
CORES = {"black", "red", "green", "yellow", "blue", "magenta", "cyan", "white"}
# cor padrão da aba pelo programa; o Warp só aceita as 8 cores ANSI do tema
COR_POR_CLI = {"codex": "green", "agy": "blue", "claude": "yellow"}


def familia(ident: str) -> str | None:
    return next((f for f in NIVEL if f in ident.lower()), None)


def resolver_advisor(cli: str, modelo: str | None, advisor: str | None, herdado: bool = False) -> str | None:
    """Devolve o advisor (alias ou id) a passar ao claude, ou None. Recusa par inválido."""
    if not advisor or advisor == "off":
        return None
    if cli != "claude":
        if herdado:
            return None
        sys.exit(f"--advisor só vale no Claude Code (esta sessão roda no {cli})")
    fp, fa = familia(modelo or ""), familia(advisor)
    erro = None
    if fa is None or fp is None:
        erro = f"não reconheço o par {modelo} + advisor {advisor}"
    elif fa == "haiku":
        erro = "o Haiku não pode ser advisor"
    elif NIVEL[fa] < NIVEL[fp]:
        erro = f"{advisor} não pode aconselhar {modelo} (o advisor precisa ser do mesmo nível ou acima)"
    elif fp == "fable" and fa != "fable":
        erro = "com o Fable de principal, só o Fable aconselha"
    if erro:
        if herdado:
            print(f"aviso: {erro}; esta etapa roda sem advisor", file=sys.stderr)
            return None
        sys.exit(erro)
    return advisor


ENV = dict(os.environ)
if SISTEMA == "linux":
    # MausBot como serviço: o servidor pode subir antes do login, sem a sessão gráfica.
    # Se faltar algo dela, pega do gerenciador do usuário (o GNOME publica lá ao fazer login).
    if not (ENV.get("WAYLAND_DISPLAY") and ENV.get("XAUTHORITY") and ENV.get("DISPLAY")):
        try:
            _sess = subprocess.run(["systemctl", "--user", "show-environment"], capture_output=True, text=True,
                                   timeout=5).stdout
            for _linha in _sess.splitlines():
                _k, _, _v = _linha.partition("=")
                if _k in ("DISPLAY", "WAYLAND_DISPLAY", "XAUTHORITY", "DBUS_SESSION_BUS_ADDRESS",
                          "XDG_SESSION_TYPE", "XDG_CURRENT_DESKTOP") and _v and not ENV.get(_k):
                    ENV[_k] = _v
        except Exception:
            pass
    ENV.setdefault("DISPLAY", ":0")

AJUDANTE = MODELOS["sonnet"][1]
SAIDA_VIVA, SAIDA_BRIEFING, SAIDA_PARADA, SAIDA_INCERTA = 4, 5, 6, 7


def ajudante_barato(cli: str, modelo: str | None) -> bool:
    return cli == "claude" and familia(modelo or "") in ("opus", "fable")


REGRA_AJUDANTE = """
Ajudante devolve resumo de até 40 linhas com a fonte de cada achado. O modelo principal só
reabre o material bruto que precisar conferir. Tarefa pequena não usa ajudante.
"""

SO_LEITURA = """
## Tarefa só de leitura

Leia e relate. Crie ou altere arquivos somente para a entrega na pasta da etapa (`{dir}`).
Se o trabalho pedir uma mudança, descreva-a no RESULTADO.md.
"""

RETOMADA = (
    "Esta é uma retomada. Leia o arquivo de estado da branch ou o ESTADO.md da etapa e o RESULTADO.md parcial, "
    "se existirem. Confira o que já foi feito e continue do próximo passo até a entrega."
)

CONTRATO = """

---

## Contrato de entrega

Esta sessão foi aberta pelo MausBot ({chefe}) e é a etapa "{etapa}" da tarefa "{grupo}".
Ele não vai ler esta conversa, só a entrega, por isso ela precisa se sustentar sozinha. Pasta da tarefa: `{run}` (resultados das etapas
anteriores, se houver, estão em `{run}/<n>-<etapa>/RESULTADO.md`).

1. Ao terminar, escreva `{dir}/RESULTADO.md` com: o que foi feito, onde está (caminhos, branch,
   commits), o que ficou de fora ou falhou (com a saída real dos testes), e decisões que {nome}
   precisa tomar. Seja direto; é isso que vai virar o resumo.
   Termine com "## Como conferi do jeito que {nome} usa". Em até 5 linhas, diga o que você abriu
   ou rodou de onde a pessoa usa, o que viu e o que faltou conferir. A última linha começa com
   `Onde {nome} vê isso agora:` e indica o caminho ou endereço e o que falta para chegar lá, se for o caso.
2. Por último, crie `{dir}/PRONTO` com uma linha: `ok` se terminou, ou `bloqueado` se parou por
   algo que só {nome} resolve (e explique o bloqueio no RESULTADO.md).
3. Não crie o PRONTO antes do RESULTADO.md estar completo.
"""

SEM_CONFIRMACAO = """
## Rodando sem confirmações

Esta sessão roda sem pedir permissão. Então: trabalhe em worktree ou branch própria, faça commit a
cada etapa, não faça push, merge, deploy nem nada que apague dados ou publique algo. Se precisar
disso, pare, registre no RESULTADO.md e marque `bloqueado`. No Claude Code uma trava bloqueia esses
comandos (push, PR, publicar, deploy, parar serviço): se ela bloquear, não contorne, só anote como
passo que falta para {{NOME}}.
"""

TRAVA = Path(__file__).resolve().with_name("trava-sem-confirmacao.py")


def settings_trava() -> Path:
    """Arquivo de settings com o gancho da trava (vale mesmo com --dangerously-skip-permissions).
    Vai por arquivo, e não por texto JSON na linha de comando, porque o PowerShell do Windows come aspas."""
    ESTADO.mkdir(parents=True, exist_ok=True)
    f = ESTADO / "trava-settings.json"
    cmd = f'"{Path(sys.executable).as_posix()}" -I "{TRAVA.as_posix()}"'
    gravar_json(f, {"hooks": {"PreToolUse": [{"matcher": "Bash|PowerShell", "hooks": [
        {"type": "command", "command": cmd}]}]}})
    return f


def worktree_isolado(pasta: Path) -> bool:
    """Pasta é um worktree ligado (não o checkout principal) numa branch que não é main/master."""
    try:
        git = lambda *x: subprocess.run(["git", "-C", str(pasta), *x], capture_output=True, text=True,
                                        check=True).stdout.strip()
        gd = Path(git("rev-parse", "--absolute-git-dir")).resolve()
        common = Path(pasta, git("rev-parse", "--git-common-dir")).resolve()
        branch = git("branch", "--show-current")
    except Exception:
        return False
    return gd != common and branch not in ("", "main", "master")


# ---------- utilidades ----------

def q(s: str) -> str:
    """Aspas para bash/zsh (Linux e Mac)."""
    return "'" + s.replace("'", "'\\''") + "'"


def qps(s: str) -> str:
    """Aspas para PowerShell (Windows)."""
    return "'" + s.replace("'", "''") + "'"


def slug(s: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", sem_acento(s).lower()).strip("-")
    return s[:40] or "tarefa"


def sem_acento(s: str) -> str:
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", "".join(c for c in s if c.isascii() and c.isprintable())).strip()


def run(*cmd, **kw):
    return subprocess.run(cmd, env=ENV, capture_output=True, text=True, timeout=20, **kw)


def abrir_uri(uri: str) -> None:
    if SISTEMA == "mac":
        run("open", uri)
    elif SISTEMA == "windows":
        os.startfile(uri)  # o mesmo que Start-Process "<uri>"
    else:
        run("xdg-open", uri)


class TravaOcupada(OSError):
    pass


@contextlib.contextmanager
def trava_arquivo(path: Path, *, esperar: bool = True):
    """Exclusão entre processos. No Windows, trava o primeiro byte do arquivo."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("ab") as f:
        if fcntl is not None:
            try:
                fcntl.flock(f, fcntl.LOCK_EX | (0 if esperar else fcntl.LOCK_NB))
            except BlockingIOError as e:
                raise TravaOcupada from e
        else:
            while True:
                f.seek(0)
                try:
                    msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
                    break
                except OSError as e:
                    if e.errno not in (errno.EACCES, errno.EAGAIN):
                        raise
                    if not esperar:
                        raise TravaOcupada from e
                    time.sleep(0.1)
        yield



def Trava():
    return trava_arquivo(ESTADO / "trava")


# ---------- configurações do Warp (os três sistemas) ----------

def limpar_antigas() -> None:
    if not LAUNCH_DIR.is_dir():
        return
    for f in LAUNCH_DIR.glob(f"{PREFIXO}*.yaml"):
        if time.time() - f.stat().st_mtime > 7 * 86400:
            f.unlink()


def gravar_launch(nome: str, grupo: str, cor: str, abas: list[dict]) -> Path:
    """Launch Configuration com uma janela, um grupo e as abas (docs: launch-configurations)."""
    LAUNCH_DIR.mkdir(parents=True, exist_ok=True)
    limpar_antigas()
    tabs = [{"title": a["title"], "group": 0, "color": cor,
             "layout": {"cwd": a["cwd"], "commands": [{"exec": a["cmd"]}]}} for a in abas]
    cfg = {"name": nome, "windows": [{"tab_groups": [{"name": grupo, "color": cor}], "tabs": tabs}]}
    arq = LAUNCH_DIR / f"{PREFIXO}{dt.datetime.now():%Y-%m-%d-%H%M%S-%f}.yaml"
    arq.write_text("---\n" + json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")  # JSON é YAML
    return arq


def gravar_tab_config(aba: dict, cor: str) -> str:
    """Tab Config de uma aba; devolve o nome do arquivo (sem .toml) para warp://tab_config/<nome>."""
    TAB_DIR.mkdir(parents=True, exist_ok=True)
    toml = "\n".join([
        f"name = {json.dumps('MausBot: aba nova')}",
        f"title = {json.dumps(aba['title'], ensure_ascii=False)}",
        f"color = {json.dumps(cor)}",
        "",
        "[[panes]]",
        'id = "main"',
        'type = "terminal"',
        f"directory = {json.dumps(aba['cwd'], ensure_ascii=False)}",
        f"commands = [{json.dumps(aba['cmd'], ensure_ascii=False)}]",
        "is_focused = true",
        "",
    ])
    (TAB_DIR / "mausbot_aba.toml").write_text(toml, encoding="utf-8")
    return "mausbot_aba"


# ---------- identificar janelas do Warp por sistema ----------

def janelas_warp_linux() -> dict[str, str]:
    r = run("wmctrl", "-lx")
    janelas = {}
    for linha in r.stdout.splitlines():
        partes = linha.split(None, 4)
        if len(partes) == 5 and "dev.warp.Warp" in partes[2]:
            janelas[partes[0]] = partes[4]
    return janelas


APPLESCRIPT_FOCAR = '''on run argv
  tell application "Warp" to activate
  tell application "System Events"
    tell process "Warp"
      repeat with alvo in argv
        repeat with w in windows
          if name of w is (alvo as text) then
            perform action "AXRaise" of w
            return "ok"
          end if
        end repeat
      end repeat
    end tell
  end tell
  return "nao achei"
end run'''

APPLESCRIPT_TITULOS = '''tell application "System Events" to tell process "Warp" to get name of every window'''

# user32 pelo PowerShell: lista as janelas visíveis do Warp e põe na frente a que tem o título pedido.
POWERSHELL_JANELAS = r'''
param([string]$Acao)
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
Add-Type @"
using System; using System.Text; using System.Runtime.InteropServices; using System.Collections.Generic;
public static class KitJanelas {
  public delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc f, IntPtr l);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  public static List<KeyValuePair<IntPtr,string>> Doprocesso(uint[] pids) {
    var r = new List<KeyValuePair<IntPtr,string>>();
    EnumWindows((h, l) => { uint p; GetWindowThreadProcessId(h, out p);
      if (IsWindowVisible(h) && Array.IndexOf(pids, p) >= 0) { var s = new StringBuilder(512); GetWindowText(h, s, 512);
        r.Add(new KeyValuePair<IntPtr,string>(h, s.ToString())); } return true; }, IntPtr.Zero);
    return r;
  }
}
"@
$pids = [uint32[]]@(Get-Process -Name warp* -ErrorAction SilentlyContinue | ForEach-Object { $_.Id })
$js = [KitJanelas]::Doprocesso($pids)
if ($Acao -eq 'titulos') { $js | ForEach-Object { $_.Value }; exit 0 }
$argsTitulos = $args
$alvos = @($js | Where-Object { $argsTitulos -ccontains $_.Value })
if ($alvos.Count -eq 1) {
  [KitJanelas]::ShowWindow($alvos[0].Key, 9) | Out-Null
  if ([KitJanelas]::SetForegroundWindow($alvos[0].Key)) { 'ok'; exit 0 }
}
'nao achei'
'''


def _powershell(*args: str) -> subprocess.CompletedProcess:
    ESTADO.mkdir(parents=True, exist_ok=True)
    script = ESTADO / "janelas.ps1"
    script.write_text(POWERSHELL_JANELAS, encoding="utf-8-sig")  # BOM: o PowerShell 5.1 lê UTF-8 certo
    return run("powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script), *args, encoding="utf-8")


def titulos_das_janelas() -> list[str]:
    try:
        if SISTEMA == "linux":
            return list(janelas_warp_linux().values())
        if SISTEMA == "mac":
            r = run("osascript", "-e", APPLESCRIPT_TITULOS)
            return [t.strip() for t in r.stdout.split(",") if t.strip()]
        r = _powershell("titulos")
        return [t.strip() for t in r.stdout.splitlines() if t.strip()]
    except Exception:
        return []


def focar_por_titulo(titulos: list[str]) -> bool:
    """Põe na frente a janela do Warp cujo título (= título da aba ativa) é um destes."""
    try:
        if SISTEMA == "linux":
            candidatas = [w for w, titulo in janelas_warp_linux().items() if titulo in titulos]
            if len(candidatas) != 1 or run("wmctrl", "-ia", candidatas[0]).returncode:
                return False
            for _ in range(5):
                ativa = run("xdotool", "getactivewindow").stdout.strip()
                if ativa.isdecimal() and int(ativa) == int(candidatas[0], 16):
                    return True
                time.sleep(0.1)
            return False
        if SISTEMA == "mac":
            r = run("osascript", "-e", APPLESCRIPT_FOCAR, *titulos)
        else:
            r = _powershell("focar", *titulos)
    except Exception:
        return False
    return r.stdout.strip().endswith("ok")


def esperar_janela(titulos: set[str], prazo: float = 15) -> bool:
    fim = time.time() + prazo
    while time.time() < fim:
        if titulos & set(titulos_das_janelas()):
            return True
        time.sleep(0.5)
    return False


def janela_da_tarefa(nome: str, grupo: str, cor: str, abas: list[dict]) -> None:
    """Mac/Windows: janela nova com o grupo da tarefa, sem digitar nada."""
    gravar_launch(nome, grupo, cor, abas)
    abrir_uri("warp://launch/" + urllib.parse.quote(nome, safe=""))
    if not esperar_janela({a["title"] for a in abas}):
        print("aviso: abri a Launch Configuration, mas não consegui conferir a janela pelo título "
              "(Mac: dê permissão de Acessibilidade ao app que roda o MausBot)", file=sys.stderr)


def aba_na_tarefa(meta: dict, aba: dict, cor: str) -> None:
    """Mac/Windows: etapa nova na janela da tarefa; sem a janela, numa janela nova com o mesmo grupo."""
    outros = [t for t in meta.get("titulos", []) if t != aba["title"]]
    if outros and focar_por_titulo(outros):
        abrir_uri(f"warp://tab_config/{gravar_tab_config(aba, cor)}")
        if esperar_janela({aba["title"]}, prazo=10):
            return
        print("aviso: abri a aba por Tab Config, mas não consegui conferir o título dela", file=sys.stderr)
        return
    janela_da_tarefa(f"MausBot {dt.datetime.now():%Y-%m-%d %H:%M:%S.%f} {meta['grupo']}", meta["grupo"], cor, [aba])


# ---------- abrir tarefa e etapa ----------

def abrir_tarefa(grupo: str, cor: str, abas: list[dict]) -> None:
    with Trava():
        janela_da_tarefa(f"MausBot {dt.datetime.now():%Y-%m-%d %H:%M:%S.%f} {grupo}", grupo, cor, abas)


# ---------- tarefas ----------

def resolver(modelo: str | None, cli: str | None, esforco: str | None) -> tuple[str, str | None, str | None]:
    """Devolve (cli, id do modelo ou None = padrão da CLI, esforço ou None = padrão do modelo)."""
    if esforco and esforco not in ESFORCOS:
        sys.exit(f"esforço inválido: {esforco} (use {', '.join(ESFORCOS)})")
    ident = None
    if modelo:
        cli_m, ident = MODELOS.get(modelo.lower(), (None, modelo))
        if cli_m is None:  # id completo: a CLI sai do prefixo
            cli_m = "codex" if ident.startswith("gpt-") else "agy" if ident.startswith("gemini") else "claude"
        if cli and cli != cli_m:
            sys.exit(f"o modelo {modelo} roda no {cli_m}, não no {cli}")
        cli = cli_m
    cli = cli or "claude"
    if cli == "claude" and not ident:
        ident = MODELOS["opus"][1]
    if cli == "agy" and ident:
        base = re.sub(r"-(low|medium|high|xhigh|max)$", "", ident)
        if base.startswith("gemini-pro-orchestrator"):
            if esforco:
                sys.exit("o Orchestrator do agy tem esforço fixo; tire o --esforco")
        elif base in AGY_ESFORCO:
            teto, padrao = AGY_ESFORCO[base]
            e = esforco or (ident[len(base) + 1:] if ident != base else padrao)
            if ESFORCOS.index(e) > ESFORCOS.index(teto):
                sys.exit(f"{base} vai até {teto} no agy")
            ident, esforco = f"{base}-{e}", None  # no agy o esforço vai no id
    return cli, ident, esforco


def cmd_agente(cli: str, modelo: str | None, esforco: str | None, sem_conf, briefing: Path,
               modo: str | None = None, advisor: str | None = None, sistema: str | None = None, *, retomar: bool = False) -> str:
    """Comando do agente na aba. Linux/Mac: bash/zsh, o briefing vai inteiro por $(cat). Windows:
    PowerShell, e o prompt é curto (aponta para o BRIEFING.md), porque passar texto longo com aspas
    para um programa no PowerShell 5.1 é frágil."""
    sistema = sistema or SISTEMA
    if sistema == "windows":
        Q = qps
        texto = f"Seu briefing completo está em {briefing.as_posix()}. Leia o arquivo inteiro e siga."
        prompt = qps(texto + (" " + RETOMADA if retomar else ""))
    else:
        Q = q
        prompt = f'"$(cat {q(str(briefing))})"'
        if retomar:
            prompt += q("\n\n" + RETOMADA)
    if sem_conf == "auto" and cli != "claude":
        sem_conf = False  # o automático só vale no Claude Code, que tem a trava; Codex e agy perguntam
    if cli == "claude":
        partes = ["claude", "--model", Q(modelo)]
        if esforco:
            partes += ["--effort", esforco]
        if advisor:
            partes += ["--advisor", Q(advisor)]
        if sem_conf:
            partes += ["--dangerously-skip-permissions", "--settings", Q(settings_trava().as_posix())]
        partes += ["--", prompt]
        if ajudante_barato(cli, modelo):
            if sistema == "windows":
                partes.insert(0, f"$env:CLAUDE_CODE_SUBAGENT_MODEL = {Q(AJUDANTE)};")
            else:
                partes[:0] = ["env", f"CLAUDE_CODE_SUBAGENT_MODEL={Q(AJUDANTE)}"]
    elif cli == "codex":
        partes = ["codex"]
        if modelo:
            partes += ["-m", Q(modelo)]
        if esforco:
            partes += ["-c", Q(f'model_reasoning_effort="{esforco}"') if sistema != "windows"
                       else Q(f"model_reasoning_effort={esforco}")]
        if sem_conf:
            partes.append("--dangerously-bypass-approvals-and-sandbox")
        partes += ["--", prompt]
    else:  # agy (Antigravity CLI)
        partes = ["agy"]
        if modelo:
            partes += ["--model", Q(modelo)]
        if modo:
            partes += ["--mode", modo]
        if sem_conf:
            partes.append("--dangerously-skip-permissions")
        partes += ["-i", prompt]
    return " ".join(partes)


def espera_briefing(meta: dict, i: int, etapa: str, b: Path, sistema: str | None = None) -> str:
    sistema = sistema or SISTEMA
    aviso = f"⏳ {meta['grupo']} · etapa {i} ({etapa}): esperando o MausBot liberar..."
    if sistema == "windows":
        return (f"Write-Host {qps(aviso)}; while (-not (Test-Path -LiteralPath {qps(str(b))})) "
                "{ Start-Sleep -Seconds 5 }; ")
    return f"echo {q(aviso)}; while [ ! -f {q(str(b))} ]; do sleep 5; done; "


RE_TITULO_EXISTE = re.compile(r"\b(que (ja|hoje) existe|que existe hoje|(what|that) already exists)\b")
RE_CAMINHO = re.compile(r"https?://\S+|(?:^|[\s`'\"(\[])(?:~|\.{1,2})?/[\w.@-]{2,}|\b[\w.-]{2,}/[\w.-]{2,}/|"
                        r"\b[\w-]+\.(?:py|md|tsx?|jsx?|json|ya?ml|toml|sh|html|css|sql|txt|swift|kt|dart|go|rs|pdf|png|mp4)\b")
RE_LUGAR = re.compile(r"\b(git ?hub|repositorios?|repos?|pastas?|projetos?|brain|ai-memory|memoria|vault|codigo|branch(es)?|"
                      r"worktrees?|kit|skills?|internet|web|npm|pypi|site|pc|runs|workspace|disco|banco|obsidian|ticktick|"
                      r"repository|folder|codebase|project)\b")
RE_ACHADO = re.compile(r"\b(nada|nenhum[a]?|nao|ach\w+|encontr\w+|existe[m]?|ha|ja|tem|usar?|use|reaproveit\w+|aproveit\w+|"
                       r"parecid\w+|pront\w+|nothing|none|no|found|exists?|has|reuse)\b")


def _plano(s: str) -> str:
    return sem_acento(s.replace("_", " ")).lower()


def secao_que_ja_existe(texto: str) -> str | None:
    """O conteúdo debaixo do título "O que já existe", ou None sem o título. Vale título com #, linha só em negrito,
    linha terminada em ":" e bloco <o_que_ja_existe>. Subtítulos ficam dentro da seção; código entre ``` não é título."""
    nivel, corpo, cerca, achou = 0, [], False, False
    for linha in texto.splitlines():
        s = linha.strip()
        if s.startswith(("```", "~~~")):
            cerca = not cerca
            continue
        m = None if cerca else (re.match(r"(#{1,6})\s*(.+)", s) or re.match(r"()\*\*(.+?)\*\*:?$", s)
                                or re.match(r"()<([^<>/]{3,})>$", s))
        if not m and not cerca and not achou and s.endswith(":") and len(s) < 80 and not s.startswith(("-", "*")):
            m = re.match(r"()(.+)", s)
        if achou:
            if not cerca and s.startswith("</"):
                break
            if m and (not nivel or (m[1] and len(m[1]) <= nivel)):
                break
            if not m:
                corpo.append(linha)
        elif m and RE_TITULO_EXISTE.search(_plano(m[2])):
            nivel, achou = len(m[1]), True
    return "\n".join(corpo).strip() if achou else None


def falta_no_briefing(texto: str) -> str | None:
    """O que falta para o briefing passar, ou None. A seção precisa dizer onde foi procurado e o que foi achado."""
    corpo = secao_que_ja_existe(texto)
    if corpo is None:
        return 'falta a seção "## O que já existe"'
    corpo = re.sub(r"<[^<>\n]*>", " ", re.sub(r"<!--.*?-->", " ", corpo, flags=re.S))  # lacuna de modelo não conta
    if not re.search(r"\w", corpo):
        return 'a seção "O que já existe" está vazia'
    if RE_CAMINHO.search(corpo):
        return None
    simples = _plano(corpo)
    if not RE_LUGAR.search(simples):
        return 'a seção "O que já existe" não diz onde você procurou'
    if not RE_ACHADO.search(simples) or len(re.findall(r"\w+", simples)) < 4:
        return 'a seção "O que já existe" diz o lugar, mas não o que você achou lá'
    return None


def recusar(msg: str, codigo: int) -> None:
    print(msg, file=sys.stderr)
    sys.exit(codigo)


def ler_briefing(arq: str | None, so_leitura: bool = False) -> str | None:
    """Lê o briefing e confere a seção "O que já existe" antes de qualquer pasta, worktree ou aba."""
    if not arq:
        return None
    p = Path(arq).expanduser()
    try:
        texto = p.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as e:
        sys.exit(f"não consegui ler o briefing {p}: {type(e).__name__}")
    falta = None if so_leitura else falta_no_briefing(texto)
    if falta:
        recusar(f"""RECUSADO, nada foi aberto: {falta} no briefing {p}.
Inclua onde você procurou e o que encontrou, com o caminho ou com "nada parecido".
Para uma tarefa que só lê e relata, use --so-leitura.""", SAIDA_BRIEFING)
    return texto


def escrever_briefing(run_dir: Path, etapa_dir: Path, texto: str) -> None:
    meta = ler_json(run_dir / "tarefa.json")
    cfg = config_etapa(meta, etapa_dir)
    etapa = etapa_dir.name.split("-", 1)[1]
    pedido = texto.rstrip()
    texto = pedido + CONTRATO.format(etapa=etapa, grupo=meta["grupo"], run=run_dir, dir=etapa_dir,
                                    nome=NOME, chefe=CHEFE)
    if cfg.get("so_leitura"):
        texto += SO_LEITURA.format(dir=etapa_dir)
    if ajudante_barato(cfg["cli"], cfg["modelo"]):
        texto += REGRA_AJUDANTE
    if cfg.get("sem_confirmacao"):
        texto += SEM_CONFIRMACAO.replace("{{NOME}}", NOME)
    gravar_atomico(etapa_dir / "BRIEFING.md", texto + "\n")
    with contextlib.suppress(Exception):  # estimativa não impede abrir a sessão
        print(tempo_parecido(tamanho_briefing(pedido), cfg.get("modelo"), etapa_dir), file=sys.stderr)


NOME = "{{NOME}}"     # o instalador troca pelo perfil
CHEFE = "{{CHEFE}}"


FIM_DO_PEDIDO = "\n## Contrato de entrega"


def tamanho_briefing(texto: str) -> int:
    return len(texto.split(FIM_DO_PEDIDO, 1)[0].strip())


def tempo_parecido(tamanho: int, modelo: str | None, menos: Path | None = None) -> str:
    amostras = []
    for pronto in sorted(RUNS.glob("*/*/PRONTO")):
        d = pronto.parent
        if re.search(r"(?i)-cont-?\d*$", d.name):
            continue
        try:
            if d == menos or pronto.read_text(encoding="utf-8").strip().lower() != "ok":
                continue
            registro = d / ".sessao.json"
            if registro.exists() and ler_json(registro).get("retomar"):
                continue
            b = d / "BRIEFING.md"
            minutos = (pronto.stat().st_mtime - b.stat().st_mtime) / 60
            if minutos < 2:
                continue
            cfg = config_etapa(ler_json(d.parent / "tarefa.json"), d)
            n = tamanho_briefing(b.read_text(encoding="utf-8"))
            amostras.append((max(n, tamanho) / max(min(n, tamanho), 1), cfg.get("modelo"), minutos))
        except (OSError, ValueError, TypeError, AttributeError):
            continue
    mesmas = [x for x in amostras if modelo and x[1] == modelo]
    mesmo_modelo = len(mesmas) >= 5
    perto = sorted(mesmas if mesmo_modelo else amostras, key=lambda x: x[0])[:10]
    if len(perto) < 3:
        return "tempo estimado: ainda não há sessões parecidas suficientes no histórico"
    duracoes = [x[2] for x in perto]
    q1, mediana, q3 = statistics.quantiles(duracoes, n=4, method="inclusive")
    frase = (f"tempo estimado: cerca de {duracao(mediana)} (metade das {len(perto)} sessões mais parecidas levou de "
             f"{duracao(q1)} a {duracao(q3)}; a mais longa, {duracao(max(duracoes))})")
    return frase if mesmo_modelo else frase + ". Poucas sessões com esse modelo: usei todos os modelos"


def duracao(minutos: float) -> str:
    m = max(1, round(minutos))
    return f"{m} min" if m < 90 else f"{m // 60} h {m % 60:02d}" if m % 60 else f"{m // 60} h"


def tempo(a) -> None:
    _, modelo, _ = resolver(a.modelo, a.cli, None)
    texto = Path(a.briefing).expanduser()
    try:
        print(tempo_parecido(tamanho_briefing(texto.read_text(encoding="utf-8-sig")), modelo))
    except (OSError, ValueError) as e:
        sys.exit(f"não consegui ler o briefing {texto}: {e}")


def gravar_atomico(arq: Path, texto: str, modo: int = 0o600) -> None:
    f = tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=arq.parent, delete=False)
    tmp = Path(f.name)
    try:
        with f:
            f.write(texto)
        tmp.chmod(modo)
        os.replace(tmp, arq)
    finally:
        tmp.unlink(missing_ok=True)


def ler_json(arq: Path) -> dict:
    dado = json.loads(arq.read_text(encoding="utf-8"))
    if not isinstance(dado, dict):
        raise ValueError("esperava um objeto JSON")
    return dado


def gravar_json(arq: Path, dado: dict) -> None:
    gravar_atomico(arq, json.dumps(dado, ensure_ascii=False, indent=2) + "\n")


def confiar_pasta(pasta: Path, cli: str) -> None:
    """Usa a configuração pessoal padrão ou a apontada pelo ambiente da própria aba."""
    if cli not in ("claude", "codex"):
        return
    try:
        if cli == "claude":
            raiz = Path(os.environ["CLAUDE_CONFIG_DIR"]).expanduser() if os.environ.get("CLAUDE_CONFIG_DIR") else HOME
            arq = raiz / ".claude.json"
        else:
            raiz = Path(os.environ.get("CODEX_HOME") or HOME / ".codex").expanduser()
            arq = raiz / "config.toml"
        with trava_arquivo(ESTADO / f"confianca-{cli}"):
            if cli == "claude":
                dado = ler_json(arq) if arq.exists() else {}
                projeto = dado.setdefault("projects", {}).setdefault(str(pasta), {})
                if projeto.get("hasTrustDialogAccepted"):
                    return
                projeto["hasTrustDialogAccepted"] = True
                raiz.mkdir(parents=True, exist_ok=True)
                modo = arq.stat().st_mode & 0o777 if arq.exists() else 0o600
                gravar_atomico(arq, json.dumps(dado, ensure_ascii=False, indent=2) + "\n", modo)
                return
            if not arq.is_file():
                return
            original = arq.read_text(encoding="utf-8")
            projetos = tomllib.loads(original).get("projects", {})
            raiz_git = run("git", "-C", str(pasta), "rev-parse", "--show-toplevel")
            alvo = Path(raiz_git.stdout.strip()).resolve() if raiz_git.returncode == 0 and raiz_git.stdout.strip() else pasta

            def entrada(p: Path) -> dict | None:
                return next((projetos[k] for k in (str(p), p.as_posix()) if k in projetos), None)

            if entrada(alvo) is not None:
                return  # preserva inclusive a escolha explícita de não confiar
            acima = next((cfg for pai in alvo.parents if (cfg := entrada(pai)) is not None), {})
            if acima.get("trust_level") != "trusted":
                return
            novo = original.rstrip() + f'\n\n[projects.{json.dumps(str(alvo), ensure_ascii=False)}]\ntrust_level = "trusted"\n'
            # Preserve o arquivo se a tabela existente não aceitar novas entradas (ex.: TOML inline).
            tomllib.loads(novo)
            gravar_atomico(arq, novo, arq.stat().st_mode & 0o777)
    except (OSError, ValueError, TypeError, AttributeError) as e:
        print(f"aviso: não consegui registrar confiança para {cli} ({type(e).__name__}); a aba pode pedir confirmação",
              file=sys.stderr)


def config_etapa(meta: dict, pasta: Path) -> dict:
    n = pasta.name.split("-", 1)[0]
    cfg = dict(meta, **(meta.get("config_etapas") or {}).get(n, {}))
    if cfg.get("so_leitura"):
        cfg["sem_confirmacao"] = False
    if cfg.get("cli") != "agy":
        cfg["modo"] = None
    return cfg


def comando_da_aba(pasta: Path, tentativa: str) -> str:
    Q = qps if SISTEMA == "windows" else q
    chamada = " ".join(Q(str(x)) for x in (sys.executable, Path(__file__).resolve(), "_executar", pasta, tentativa))
    return "& " + chamada if SISTEMA == "windows" else chamada


def preparar_tentativa(pasta: Path, *, retomar: bool = False) -> str:
    tentativa = uuid.uuid4().hex
    gravar_json(pasta / ".sessao.json", {"tentativa": tentativa, "estado": "pendente", "retomar": retomar})
    return comando_da_aba(pasta, tentativa)


def executar_etapa(a) -> None:
    """Mantém a trava enquanto a aba espera ou o programa está aberto."""
    d = Path(a.pasta)
    arq = d / ".sessao.json"
    with trava_arquivo(d / ".sessao.lock"):
        reg = ler_json(arq)
        if reg.get("tentativa") != a.tentativa or reg.get("estado") != "pendente":
            return  # URI atrasada ou duplicada de uma tentativa que já foi substituída
        reg["estado"] = "esperando"
        gravar_json(arq, reg)
        b = d / "BRIEFING.md"
        if not b.is_file():
            print(f"{d.name}: esperando o briefing em {b}", flush=True)
        while not b.is_file():
            time.sleep(1)
        cfg = config_etapa(ler_json(d.parent / "tarefa.json"), d)
        pasta = Path(cfg["pasta"])
        confiar_pasta(pasta, cfg["cli"])
        cmd = cmd_agente(cfg["cli"], cfg["modelo"], cfg.get("esforco"), cfg.get("sem_confirmacao"), b,
                         cfg.get("modo"), cfg.get("advisor"), retomar=reg["retomar"])
        if SISTEMA == "windows":
            comando = ["powershell", "-NoProfile", "-EncodedCommand",
                       base64.b64encode((cmd + "; exit $LASTEXITCODE").encode("utf-16-le")).decode("ascii")]
        else:
            comando = ["bash", "-c", "exec " + cmd]
        reg["estado"] = "rodando"
        gravar_json(arq, reg)
        try:
            iniciado = subprocess.Popen(comando, cwd=pasta)
        except OSError as e:
            reg["estado"] = "encerrada"
            gravar_json(arq, reg)
            sys.exit(f"não consegui iniciar {cfg['cli']}: {e}")
        with iniciado as processo:
            reg["pid"] = processo.pid
            gravar_json(arq, reg)
            codigo = processo.wait()
        reg["estado"] = "encerrada"
        gravar_json(arq, reg)
    sys.exit(codigo)


def achar_etapa(run_dir: Path, etapa_arg: str) -> Path:
    nome = slug(etapa_arg)
    alvos = []
    for d in run_dir.iterdir():
        n, _, etapa = d.name.partition("-")
        if d.is_dir() and n.isdigit() and etapa and (etapa_arg in (d.name, n) or nome == etapa):
            alvos.append(d)
    if len(alvos) != 1:
        sys.exit(f"etapa não encontrada (ou ambígua): {etapa_arg}")
    return alvos[0]


def cor_etapa(meta: dict, cli: str) -> str:
    cor = meta.get("cor", "blue")
    return cor if meta.get("cor_fixa") else COR_POR_CLI.get(cli, cor)


def sessao_parada(d: Path, reg: dict, cfg: dict) -> bool:
    if reg.get("estado") == "esperando" and not (d / "BRIEFING.md").is_file():
        return True
    if cfg["cli"] != "claude" or not reg.get("pid") or SISTEMA == "windows":
        return False
    raiz = Path(os.environ.get("CLAUDE_CONFIG_DIR") or HOME / ".claude").expanduser()
    with contextlib.suppress(OSError, ValueError, TypeError):
        arq = raiz / "sessions" / f"{reg['pid']}.json"
        if arq.stat().st_mtime >= (d / ".sessao.json").stat().st_mtime:
            sessao = ler_json(arq)
            return sessao.get("status") == "idle" and Path(sessao.get("cwd", "")) == Path(cfg["pasta"])
    return False


def processo_saiu(reg: dict) -> bool:
    if SISTEMA == "windows" or type(reg.get("pid")) is not int or reg["pid"] <= 0:
        return False
    try:
        os.kill(reg["pid"], 0)
    except ProcessLookupError:
        return True
    except OSError:
        pass
    return False


def reabrir(a) -> None:
    run_dir = pasta_da_tarefa(a.run)
    d = achar_etapa(run_dir, a.etapa)
    arq = d / ".sessao.json"
    with Trava():
        try:
            meta = ler_json(run_dir / "tarefa.json")
            cfg = config_etapa(meta, d)
            pasta = cfg["pasta"]
            cli = cfg["cli"]
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            recusar(f"não deu para ler a configuração da etapa {d.name}", SAIDA_INCERTA)
        n = int(d.name.split("-", 1)[0])
        titulos = meta.get("titulos", [])
        if not isinstance(titulos, list) or not 1 <= n <= len(titulos):
            recusar(f"não há título registrado para {d.name}", SAIDA_INCERTA)
        titulo = titulos[n - 1]
        if any((d / nome).exists() for nome in ("PRONTO", "CANCELADA", "CANCELADA.md")):
            sys.exit(f"a etapa {d.name} já foi entregue ou cancelada")
        if not (d / "BRIEFING.md").is_file():
            recusar(f"a etapa {d.name} está esperando briefing; use warp-sessao liberar", SAIDA_PARADA)
        try:
            if not arq.is_file():
                recusar(f"não há registro de execução para {d.name}; confira a aba no Warp", SAIDA_INCERTA)
            with trava_arquivo(d / ".sessao.lock", esperar=False):
                if (d / "PRONTO").exists():
                    sys.exit(f"a etapa {d.name} já foi entregue")
                reg = ler_json(arq)
                estado = reg.get("estado")
                if estado not in ("pendente", "esperando", "encerrada") and not (
                    estado == "rodando" and processo_saiu(reg)
                ):
                    recusar(f"não deu para confirmar se a sessão anterior de {d.name} encerrou", SAIDA_INCERTA)
                if a.simular:
                    print(f"aba: {titulo}\npasta: {pasta}\ncomando: {comando_da_aba(d, '<nova-tentativa>')}")
                    return
                cmd = preparar_tentativa(d, retomar=reg.get("retomar", False) or estado != "pendente")
        except TravaOcupada:
            try:
                parada = sessao_parada(d, ler_json(arq), cfg)
            except (OSError, ValueError):
                recusar(f"não deu para confirmar o estado da sessão de {d.name}", SAIDA_INCERTA)
            if parada:
                recusar(f"a etapa {d.name} está parada com a aba aberta; continue pela mesma aba", SAIDA_PARADA)
            recusar(f"a sessão de {d.name} ainda está aberta; continue pela mesma aba", SAIDA_VIVA)
        except (OSError, ValueError):
            recusar(f"não deu para confirmar a sessão anterior de {d.name}; abra o Warp para verificar a aba", SAIDA_INCERTA)
        aba_na_tarefa(meta, {"title": titulo, "cwd": pasta, "cmd": cmd}, cor_etapa(meta, cli))
    print(d)


def titulo_aba(grupo: str, i: int, etapa: str, unica: bool) -> str:
    if unica:
        return grupo
    return f"{i} · {etapa} · {grupo[:24]}"  # único: a tarefa é achada pelo título da aba


def aba_etapa(meta: dict, run_dir: Path, i: int, etapa: str, unica: bool, cmd: str | None = None) -> dict:
    d = run_dir / f"{i}-{slug(etapa)}"
    d.mkdir(exist_ok=True)
    if cmd is None:
        with trava_arquivo(d / ".sessao.lock"):
            cmd = preparar_tentativa(d)
    else:  # warp-sessao teste abre apenas uma demonstração, sem chamar uma IA
        cmd = espera_briefing(meta, i, etapa, d / "BRIEFING.md") + cmd
    return {"title": titulo_aba(meta["grupo"], i, etapa, unica), "cwd": meta["pasta"], "cmd": cmd}


def abrir(a) -> None:
    pasta = Path(a.pasta).expanduser().resolve()
    if not pasta.is_dir():
        sys.exit(f"a pasta não existe: {pasta}")
    if pasta == HOME:  # o Claude Code nunca guarda confiança na pasta pessoal: perguntaria toda vez
        sys.exit("não abro tarefa na pasta pessoal; use a pasta do projeto (ou ~/Workspace)")
    etapas = [e.strip() for e in (a.etapas or "tarefa").split(",") if e.strip()]
    if not etapas or len({slug(e) for e in etapas}) != len(etapas):
        sys.exit("informe nomes de etapa distintos")
    so_leitura = getattr(a, "so_leitura", None) is True
    briefing = ler_briefing(a.briefing, so_leitura)
    agora = dt.datetime.now()
    cli, modelo, esforco = resolver(a.modelo, a.cli, a.esforco)  # valida tudo antes de criar a pasta
    if a.modo and cli != "agy":
        sys.exit("--modo só vale para o agy")
    advisor = resolver_advisor(cli, modelo, getattr(a, "advisor", None))
    cor_fixa = a.cor in CORES  # --cor vale para todas as abas da tarefa; sem ele, a cor sai do programa
    cor = a.cor if cor_fixa else COR_POR_CLI.get(cli, "blue")
    sem_conf = a.sem_confirmacao
    if not sem_conf and not getattr(a, "com_confirmacao", False) and cli == "claude" and worktree_isolado(pasta):
        sem_conf = "auto"  # worktree próprio roda sem pedir permissão, com a trava
    run_dir = RUNS / f"{agora:%Y-%m-%d-%H%M%S}-{slug(a.grupo)}"
    try:
        run_dir.mkdir(parents=True)
    except FileExistsError:
        run_dir = RUNS / f"{agora:%Y-%m-%d-%H%M%S-%f}-{slug(a.grupo)}"
        run_dir.mkdir()
    meta = {"grupo": a.grupo, "pasta": str(pasta), "etapas": etapas, "cli": cli, "modelo": modelo,
            "esforco": esforco, "advisor": advisor, "modo": a.modo, "sem_confirmacao": sem_conf, "cor": cor,
            "cor_fixa": cor_fixa, "sistema": SISTEMA, "so_leitura": so_leitura}
    unica = len(etapas) == 1
    abas = [aba_etapa(meta, run_dir, i, e, unica, getattr(a, "cmd_teste", None)) for i, e in enumerate(etapas, 1)]
    meta["titulos"] = [x["title"] for x in abas]
    gravar_json(run_dir / "tarefa.json", meta)
    if briefing is not None:
        escrever_briefing(run_dir, run_dir / f"1-{slug(etapas[0])}", briefing)
    abrir_tarefa(a.grupo, cor, abas)
    print(run_dir)


def pasta_da_tarefa(x: str) -> Path:
    run_dir = Path(x).expanduser().resolve()
    if not (run_dir / "tarefa.json").is_file():
        sys.exit(f"não é uma pasta de tarefa do warp-sessao (sem tarefa.json): {run_dir}")
    return run_dir


def etapa(a) -> None:
    run_dir = pasta_da_tarefa(a.run)
    with Trava():
        arq = run_dir / "tarefa.json"
        meta = ler_json(arq)
        so_leitura = bool(meta.get("so_leitura") or getattr(a, "so_leitura", False))
        briefing = ler_briefing(a.briefing, so_leitura)
        n = len(meta["etapas"]) + 1
        cfg = dict(meta, so_leitura=so_leitura)
        modelo_arg, cli_arg, esforco_arg, adv = (getattr(a, k, None) for k in ("modelo", "cli", "esforco", "advisor"))
        if modelo_arg or cli_arg or esforco_arg or adv:
            mesma_cli = not (modelo_arg or cli_arg) or resolver(modelo_arg, cli_arg, None)[0] == meta["cli"]
            cli, modelo, esforco = resolver(modelo_arg or (meta["modelo"] if mesma_cli else None),
                                            cli_arg or (meta["cli"] if mesma_cli else None),
                                            esforco_arg or (meta.get("esforco") if mesma_cli else None))
            advisor = (resolver_advisor(cli, modelo, adv) if adv
                       else resolver_advisor(cli, modelo, meta.get("advisor"), herdado=True))
            cfg.update(cli=cli, modelo=modelo, esforco=esforco, advisor=advisor)
        meta.setdefault("config_etapas", {})[str(n)] = {
            k: cfg.get(k) for k in ("cli", "modelo", "esforco", "advisor", "so_leitura")}
        aba = aba_etapa(cfg, run_dir, n, a.nome, False, getattr(a, "cmd_teste", None))
        meta["etapas"].append(a.nome)
        meta.setdefault("titulos", []).append(aba["title"])
        gravar_json(arq, meta)
        d = run_dir / f"{n}-{slug(a.nome)}"
        if briefing is not None:
            escrever_briefing(run_dir, d, briefing)
        aba_na_tarefa(meta, aba, cor_etapa(meta, cfg["cli"]))
    print(d)


def liberar(a) -> None:
    run_dir = pasta_da_tarefa(a.run)
    with Trava():
        d = achar_etapa(run_dir, a.etapa)
        if (d / "BRIEFING.md").exists():
            sys.exit(f"a etapa {d.name} já foi liberada")
        arq = run_dir / "tarefa.json"
        meta = ler_json(arq)
        so_leitura = bool(config_etapa(meta, d).get("so_leitura") or getattr(a, "so_leitura", False))
        briefing = ler_briefing(a.briefing, so_leitura)
        n = d.name.split("-", 1)[0]
        if so_leitura:
            meta.setdefault("config_etapas", {}).setdefault(n, {})["so_leitura"] = True
            gravar_json(arq, meta)
        escrever_briefing(run_dir, d, briefing)
    print(d)


def teste(a) -> None:
    """Tarefa A com 2 etapas, tarefa B com 1, depois etapa 3 na A. Os comandos só ecoam."""
    eco = ("Write-Host 'teste do MausBot: esta aba rodou. Pode fechar.'" if SISTEMA == "windows"
           else "echo 'teste do MausBot: esta aba rodou. Pode fechar.'")
    (HOME / "Workspace").mkdir(exist_ok=True)
    base = dict(pasta=str(HOME / "Workspace"), briefing=None, modelo="haiku", esforco=None, cli=None, modo=None,
                sem_confirmacao=False, cor="blue", cmd_teste=eco)
    for g, et in [("Teste A", "pesquisa,plano"), ("Teste B", None)]:
        abrir(argparse.Namespace(grupo=g, etapas=et, **base))
    ra = sorted(RUNS.glob("*-teste-a"))[-1]
    etapa(argparse.Namespace(run=str(ra), nome="revisao", briefing=None, cmd_teste=eco))
    for r in [ra, sorted(RUNS.glob("*-teste-b"))[-1]]:
        for d in r.iterdir():
            if d.is_dir():
                (d / "BRIEFING.md").write_text("teste\n", encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("abrir")
    p.add_argument("--grupo", required=True)
    p.add_argument("--pasta", required=True)
    p.add_argument("--etapas")
    p.add_argument("--briefing")
    p.add_argument("--modelo")
    p.add_argument("--esforco", choices=ESFORCOS)
    p.add_argument("--cli", choices=["claude", "codex", "agy"])
    p.add_argument("--modo", choices=["plan", "auto", "accept-edits"])
    p.add_argument("--advisor", help="opus|fable|sonnet ou id completo (só Claude Code)")
    p.add_argument("--sem-confirmacao", action="store_true")
    p.add_argument("--com-confirmacao", action="store_true",
                   help="pede permissão mesmo em worktree próprio (o padrão lá é sem, com a trava)")
    p.add_argument("--cor", help="padrão: pelo programa (codex verde, agy azul, claude amarelo)")
    p.add_argument("--so-leitura", action="store_true", help="só lê e relata; dispensa a seção O que já existe")
    p.set_defaults(f=abrir)
    p = sub.add_parser("etapa")
    p.add_argument("run")
    p.add_argument("nome")
    p.add_argument("--briefing")
    p.add_argument("--modelo")
    p.add_argument("--esforco", choices=ESFORCOS)
    p.add_argument("--cli", choices=["claude", "codex", "agy"])
    p.add_argument("--advisor", help="opus|fable|sonnet, id completo ou off (sem: herda da tarefa)")
    p.add_argument("--so-leitura", action="store_true", help="abre esta etapa só para leitura e relato")
    p.set_defaults(f=etapa)
    p = sub.add_parser("liberar")
    p.add_argument("run")
    p.add_argument("etapa")
    p.add_argument("--briefing", required=True)
    p.add_argument("--so-leitura", action="store_true", help="libera esta etapa só para leitura e relato")
    p.set_defaults(f=liberar)
    p = sub.add_parser("reabrir", help="recupera a aba e retoma uma etapa registrada")
    p.add_argument("run")
    p.add_argument("etapa")
    p.add_argument("--simular", action="store_true")
    p.set_defaults(f=reabrir)
    p = sub.add_parser("tempo", help="estima a duração pelo histórico local")
    p.add_argument("--briefing", required=True)
    p.add_argument("--modelo")
    p.add_argument("--cli", choices=["claude", "codex", "agy"])
    p.set_defaults(f=tempo)
    p = sub.add_parser("_executar")
    p.add_argument("pasta")
    p.add_argument("tentativa")
    p.set_defaults(f=executar_etapa)
    p = sub.add_parser("teste")
    p.set_defaults(f=teste)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
