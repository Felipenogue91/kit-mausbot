#!/usr/bin/env python3
"""Abre tarefas de agente no Warp, em abas do MausBot (Linux, Mac e Windows).

Uma tarefa = um grupo de abas (uma aba por etapa). O código de cada sistema:

  Linux (testado no sistema de origem: Warp 0.2026.11.18, GNOME Wayland, Warp em XWayland)
    Uma janela só do MausBot. Sem ela: Launch Configuration (YAML com tab_groups) aberta por
    warp://launch/<nome>, que sempre cria janela nova; o id X dela fica salvo. Com ela: foca a janela
    (wmctrl), abre a aba por Tab Config (warp://tab_config/<arquivo>), que cai no grupo ATIVO da janela
    ativa. Grupo novo = paleta de comandos (Ctrl+Shift+P) -> "Create Tab Group From Active..." -> digita
    o nome. Teclas por ydotool, só com a janela do MausBot em foco (nunca digita na janela do dono).

  Mac e Windows (escrito pela documentação do Warp; NÃO testado numa máquina de verdade)
    Uma janela por tarefa, sem digitar nada: a Launch Configuration já cria a janela com o grupo,
    a cor e as abas. Etapa nova: põe a janela da tarefa na frente pelo título (Mac: AppleScript com
    System Events, que pede permissão de Acessibilidade; Windows: user32 pelo PowerShell) e abre a aba
    por Tab Config, que entra na janela ativa. Se não achar a janela, a etapa abre numa janela nova,
    com o mesmo grupo. Abrir URI: `open` no Mac, `Start-Process` (os.startfile) no Windows.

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
  warp-sessao teste                                           2 tarefas de mentira, não gasta sessão

  MODELO: fable|opus|sonnet|haiku (Claude Code), astra|sol (Codex), neon|hydrogen|carbon|orquestrador
  (agy) ou o id completo. Como escrever o briefing para cada modelo: skill ~/.agents/skills/prompt-por-modelo.
  --advisor só no Claude Code; quando ligar e qual: skill ~/.agents/skills/advisor-por-tarefa.
"""
from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import json
import os
import re
import subprocess
import sys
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
    ENV.setdefault("YDOTOOL_SOCKET", f"/run/user/{os.getuid()}/.ydotool_socket")

# códigos de tecla (evdev) para o ydotool (só Linux)
CTRL, SHIFT, ENTER, ESC, P, PAGEDOWN = 29, 42, 28, 1, 25, 109

CONTRATO = """

---

## Contrato de entrega

Esta sessão foi aberta pelo MausBot ({{CHEFE}}) e é a etapa "{etapa}" da tarefa "{grupo}".
Ele não vai ler esta conversa, só a entrega, por isso ela precisa se sustentar sozinha. Pasta da tarefa: `{run}` (resultados das etapas
anteriores, se houver, estão em `{run}/<n>-<etapa>/RESULTADO.md`).

1. Ao terminar, escreva `{dir}/RESULTADO.md` com: o que foi feito, onde está (caminhos, branch,
   commits), o que ficou de fora ou falhou (com a saída real dos testes), e decisões que {{NOME}}
   precisa tomar. Seja direto; é isso que vai virar o resumo.
2. Por último, crie `{dir}/PRONTO` com uma linha: `ok` se terminou, ou `bloqueado` se parou por
   algo que só {{NOME}} resolve (e explique o bloqueio no RESULTADO.md).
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
    f.write_text(json.dumps({"hooks": {"PreToolUse": [{"matcher": "Bash|PowerShell", "hooks": [
        {"type": "command", "command": cmd}]}]}}), encoding="utf-8")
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


class SemFoco(RuntimeError):
    pass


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


@contextlib.contextmanager
def trava_arquivo(path: Path):
    """Uma abertura por vez (várias conversas do MausBot podem abrir tarefas ao mesmo tempo)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path, os.O_CREAT | os.O_RDWR, 0o600)
    try:
        if fcntl is not None:
            fcntl.flock(fd, fcntl.LOCK_EX)
        else:
            while True:
                os.lseek(fd, 0, os.SEEK_SET)
                try:
                    msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
                    break
                except OSError:
                    time.sleep(0.1)
        yield
    finally:
        with contextlib.suppress(Exception):
            if fcntl is not None:
                fcntl.flock(fd, fcntl.LOCK_UN)
            else:
                os.lseek(fd, 0, os.SEEK_SET)
                msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
        os.close(fd)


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
    arq = LAUNCH_DIR / f"{PREFIXO}{dt.datetime.now():%Y-%m-%d-%H%M%S}.yaml"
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


# ---------- Linux: janela única do MausBot (XWayland) ----------

def janelas_warp() -> dict[int, str]:
    out = run("wmctrl", "-lx").stdout
    js = {}
    for linha in out.splitlines():
        partes = linha.split(None, 4)
        if len(partes) >= 3 and "dev.warp.Warp" in partes[2]:
            js[int(partes[0], 16)] = partes[4] if len(partes) == 5 else ""
    return js


def titulo(w: int) -> str:
    return run("xdotool", "getwindowname", str(w)).stdout.strip()


def janela_mausbot() -> int | None:
    f = ESTADO / "janela"
    if f.exists():
        w = int(f.read_text().strip() or 0)
        if w in janelas_warp():
            return w
    return None


def ativa() -> int:
    r = run("xdotool", "getactivewindow")
    return int(r.stdout.strip()) if r.returncode == 0 and r.stdout.strip() else 0


def focar(w: int) -> None:
    for _ in range(4):
        if ativa() == w:
            return
        run("wmctrl", "-i", "-a", hex(w))
        time.sleep(0.5)
    if ativa() != w:
        raise SemFoco("não consegui pôr a janela do MausBot em foco")


def teclas(w: int, *combo: int) -> None:
    """Aperta a combinação (ex.: CTRL, SHIFT, P) só se a janela do MausBot estiver em foco."""
    if ativa() != w:
        raise SemFoco("o foco saiu da janela do MausBot; parei para não digitar em outra janela")
    seq = [f"{c}:1" for c in combo] + [f"{c}:0" for c in reversed(combo)]
    run("ydotool", "key", *seq)
    time.sleep(0.25)


def digitar(w: int, texto: str) -> None:
    if ativa() != w:
        raise SemFoco("o foco saiu da janela do MausBot; parei para não digitar em outra janela")
    run("ydotool", "type", "--", sem_acento(texto))
    time.sleep(0.4)


def esperar_titulo(w: int, alvo: str, prazo: float = 10) -> bool:
    fim = time.time() + prazo
    while time.time() < fim:
        if titulo(w) == alvo:
            return True
        time.sleep(0.3)
    return False


def janela_nova(nome: str, grupo: str, cor: str, abas: list[dict]) -> int:
    """Linux: cria a janela do MausBot com o primeiro grupo; devolve o id X dela."""
    gravar_launch(nome, grupo, cor, abas)
    antes = set(janelas_warp())
    abrir_uri("warp://launch/" + urllib.parse.quote(nome, safe=""))
    titulos = {a["title"] for a in abas}
    fim = time.time() + 15
    while time.time() < fim:
        for w in [w for w in janelas_warp() if w not in antes]:
            if titulo(w) in titulos:
                ESTADO.mkdir(parents=True, exist_ok=True)
                (ESTADO / "janela").write_text(str(w))
                return w
        time.sleep(0.5)
    sys.exit("abri a janela no Warp mas não consegui identificá-la (o Warp está aberto?)")


def aba_na_janela(w: int, aba: dict, cor: str) -> None:
    """Linux: abre uma aba no grupo ativo da janela do MausBot."""
    nome = gravar_tab_config(aba, cor)
    focar(w)
    abrir_uri(f"warp://tab_config/{nome}")
    if not esperar_titulo(w, aba["title"]):
        sys.exit(f"a aba '{aba['title']}' não apareceu na janela do MausBot")


def grupo_da_aba_ativa(w: int, nome: str) -> None:
    """Linux: transforma a aba ativa num grupo novo e dá nome a ele."""
    focar(w)
    teclas(w, CTRL, SHIFT, P)
    time.sleep(0.7)
    digitar(w, "Create Tab Group From Active")
    time.sleep(0.6)
    teclas(w, ENTER)
    time.sleep(0.8)  # o Warp abre o nome "New Group" já selecionado para edição
    digitar(w, nome)
    teclas(w, ENTER)


def ir_para_tarefa(w: int, titulos: set[str]) -> bool:
    focar(w)
    vistos = []
    for _ in range(80):
        t = titulo(w)
        if t in titulos:
            return True
        if vistos.count(t) >= 2:
            return False
        vistos.append(t)
        teclas(w, CTRL, PAGEDOWN)
        time.sleep(0.2)
    return False


# ---------- Mac e Windows: uma janela por tarefa ----------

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
param([string]$Acao, [string[]]$Titulos)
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
foreach ($t in $Titulos) { foreach ($j in $js) { if ($j.Value -eq $t) {
  [KitJanelas]::ShowWindow($j.Key, 9) | Out-Null; [KitJanelas]::SetForegroundWindow($j.Key) | Out-Null; 'ok'; exit 0 } } }
'nao achei'
'''


def _powershell(*args: str) -> subprocess.CompletedProcess:
    ESTADO.mkdir(parents=True, exist_ok=True)
    script = ESTADO / "janelas.ps1"
    script.write_text(POWERSHELL_JANELAS, encoding="utf-8-sig")  # BOM: o PowerShell 5.1 lê UTF-8 certo
    return run("powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script), *args)


def titulos_das_janelas() -> list[str]:
    try:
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
    if focar_por_titulo(list(meta.get("titulos") or [])[:-1]):
        time.sleep(0.4)
        abrir_uri(f"warp://tab_config/{gravar_tab_config(aba, cor)}")
        if esperar_janela({aba["title"]}, prazo=10):
            return
        print("aviso: abri a aba por Tab Config, mas não consegui conferir o título dela", file=sys.stderr)
        return
    janela_da_tarefa(f"MausBot {dt.datetime.now():%Y-%m-%d %H:%M:%S} {meta['grupo']}", meta["grupo"], cor, [aba])


# ---------- abrir tarefa e etapa ----------

def abrir_tarefa(grupo: str, cor: str, abas: list[dict]) -> int | None:
    """Grupo novo com as abas. Devolve o id da janela (Linux) ou None (Mac/Windows)."""
    nome = f"MausBot {dt.datetime.now():%Y-%m-%d %H:%M:%S} {grupo}"
    with Trava():
        if SISTEMA != "linux":
            janela_da_tarefa(nome, grupo, cor, abas)
            return None
        w = janela_mausbot()
        if w is None:
            return janela_nova(nome, grupo, cor, abas)
        try:
            aba_na_janela(w, abas[0], cor)
            grupo_da_aba_ativa(w, grupo)
            for a in abas[1:]:
                aba_na_janela(w, a, cor)
        except SemFoco as e:
            sys.exit(f"{e}. As abas que já abriram ficaram na janela do MausBot; confira o grupo.")
        return w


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
               modo: str | None = None, advisor: str | None = None, sistema: str | None = None) -> str:
    """Comando do agente na aba. Linux/Mac: bash/zsh, o briefing vai inteiro por $(cat). Windows:
    PowerShell, e o prompt é curto (aponta para o BRIEFING.md), porque passar texto longo com aspas
    para um programa no PowerShell 5.1 é frágil."""
    sistema = sistema or SISTEMA
    if sistema == "windows":
        Q = qps
        prompt = qps(f"Seu briefing completo está em {briefing.as_posix()}. Leia o arquivo inteiro e siga.")
    else:
        Q = q
        prompt = f'"$(cat {q(str(briefing))})"'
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


def escrever_briefing(run_dir: Path, etapa_dir: Path, texto: str) -> None:
    meta = json.loads((run_dir / "tarefa.json").read_text(encoding="utf-8"))
    etapa = etapa_dir.name.split("-", 1)[1]
    texto = texto.rstrip() + CONTRATO.replace("{{NOME}}", NOME).replace("{{CHEFE}}", CHEFE).format(
        etapa=etapa, grupo=meta["grupo"], run=run_dir, dir=etapa_dir)
    if meta.get("sem_confirmacao"):
        texto += SEM_CONFIRMACAO.replace("{{NOME}}", NOME)
    tmp = etapa_dir / ".BRIEFING.tmp"
    tmp.write_text(texto + "\n", encoding="utf-8")
    tmp.chmod(0o600)
    os.replace(tmp, etapa_dir / "BRIEFING.md")  # atômico: a aba nunca lê um briefing pela metade


NOME = "{{NOME}}"     # o instalador troca pelo perfil
CHEFE = "{{CHEFE}}"


def titulo_aba(grupo: str, i: int, etapa: str, unica: bool) -> str:
    if unica:
        return grupo
    return f"{i} · {etapa} · {grupo[:24]}"  # único: a tarefa é achada pelo título da aba


def aba_etapa(meta: dict, run_dir: Path, i: int, etapa: str, unica: bool, cmd: str | None = None) -> dict:
    d = run_dir / f"{i}-{slug(etapa)}"
    d.mkdir(exist_ok=True)
    b = d / "BRIEFING.md"
    if cmd is None:
        cmd = cmd_agente(meta["cli"], meta["modelo"], meta.get("esforco"), meta["sem_confirmacao"], b, meta.get("modo"),
                         meta.get("advisor"))
    return {"title": titulo_aba(meta["grupo"], i, etapa, unica), "cwd": meta["pasta"],
            "cmd": espera_briefing(meta, i, etapa, b) + cmd}


def abrir(a) -> None:
    pasta = Path(a.pasta).expanduser().resolve()
    if not pasta.is_dir():
        sys.exit(f"a pasta não existe: {pasta}")
    if pasta == HOME:  # o Claude Code nunca guarda confiança na pasta pessoal: perguntaria toda vez
        sys.exit("não abro tarefa na pasta pessoal; use a pasta do projeto (ou ~/Workspace)")
    etapas = [e.strip() for e in (a.etapas or "tarefa").split(",") if e.strip()]
    carimbo = dt.datetime.now().strftime("%Y-%m-%d-%H%M%S")
    cli, modelo, esforco = resolver(a.modelo, a.cli, a.esforco)  # valida tudo antes de criar a pasta
    if a.modo and cli != "agy":
        sys.exit("--modo só vale para o agy")
    advisor = resolver_advisor(cli, modelo, getattr(a, "advisor", None))
    cor_fixa = a.cor in CORES  # --cor vale para todas as abas da tarefa; sem ele, a cor sai do programa
    cor = a.cor if cor_fixa else COR_POR_CLI.get(cli, "blue")
    sem_conf = a.sem_confirmacao
    if not sem_conf and not getattr(a, "com_confirmacao", False) and cli == "claude" and worktree_isolado(pasta):
        sem_conf = "auto"  # worktree próprio roda sem pedir permissão, com a trava
    run_dir = RUNS / f"{carimbo}-{slug(a.grupo)}"
    run_dir.mkdir(parents=True)
    meta = {"grupo": a.grupo, "pasta": str(pasta), "etapas": etapas, "cli": cli, "modelo": modelo,
            "esforco": esforco, "advisor": advisor, "modo": a.modo, "sem_confirmacao": sem_conf, "cor": cor,
            "cor_fixa": cor_fixa, "sistema": SISTEMA}
    unica = len(etapas) == 1
    abas = [aba_etapa(meta, run_dir, i, e, unica, getattr(a, "cmd_teste", None)) for i, e in enumerate(etapas, 1)]
    meta["titulos"] = [x["title"] for x in abas]
    (run_dir / "tarefa.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    if a.briefing:
        escrever_briefing(run_dir, run_dir / f"1-{slug(etapas[0])}",
                          Path(a.briefing).expanduser().read_text(encoding="utf-8"))
    meta["janela"] = abrir_tarefa(a.grupo, cor, abas)
    (run_dir / "tarefa.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(run_dir)


def pasta_da_tarefa(x: str) -> Path:
    run_dir = Path(x).expanduser().resolve()
    if not (run_dir / "tarefa.json").is_file():
        sys.exit(f"não é uma pasta de tarefa do warp-sessao (sem tarefa.json): {run_dir}")
    return run_dir


def etapa(a) -> None:
    run_dir = pasta_da_tarefa(a.run)
    meta = json.loads((run_dir / "tarefa.json").read_text(encoding="utf-8"))
    n = 1 + max(int(d.name.split("-", 1)[0]) for d in run_dir.iterdir() if d.is_dir() and d.name[0].isdigit())
    cfg = meta
    adv = getattr(a, "advisor", None)
    if getattr(a, "modelo", None) or getattr(a, "esforco", None) or getattr(a, "cli", None) or adv:
        # etapa com outro modelo/esforço: o que não vier herda da tarefa
        mesma_cli = not (a.modelo or a.cli) or resolver(a.modelo, a.cli, None)[0] == meta["cli"]
        base_modelo = a.modelo or (meta["modelo"] if mesma_cli else None)
        cli, modelo, esforco = resolver(base_modelo, a.cli or (meta["cli"] if mesma_cli else None),
                                        a.esforco or (meta.get("esforco") if mesma_cli else None))
        advisor = (resolver_advisor(cli, modelo, adv) if adv
                   else resolver_advisor(cli, modelo, meta.get("advisor"), herdado=True))
        cfg = dict(meta, cli=cli, modelo=modelo, esforco=esforco, advisor=advisor,
                   modo=meta.get("modo") if cli == "agy" else None)
        meta.setdefault("config_etapas", {})[str(n)] = {"cli": cli, "modelo": modelo, "esforco": esforco,
                                                       "advisor": advisor}
    aba = aba_etapa(cfg, run_dir, n, a.nome, False, getattr(a, "cmd_teste", None))
    meta["etapas"].append(a.nome)
    meta.setdefault("titulos", []).append(aba["title"])
    (run_dir / "tarefa.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    if a.briefing:
        escrever_briefing(run_dir, run_dir / f"{n}-{slug(a.nome)}",
                          Path(a.briefing).expanduser().read_text(encoding="utf-8"))
    cor = meta.get("cor", "blue") if meta.get("cor_fixa") else COR_POR_CLI.get(cfg["cli"], meta.get("cor", "blue"))
    with Trava():
        if SISTEMA != "linux":
            aba_na_tarefa(meta, aba, cor)
        else:
            w = janela_mausbot()
            try:
                if w is not None and meta.get("janela") == w and (ir_para_tarefa(w, {meta["titulos"][-2]})
                                                                or ir_para_tarefa(w, set(meta["titulos"][:-1]))):
                    aba_na_janela(w, aba, cor)
                elif w is not None:  # grupo da tarefa não existe mais nessa janela: grupo novo
                    aba_na_janela(w, aba, cor)
                    grupo_da_aba_ativa(w, meta["grupo"])
                    meta["janela"] = w
                else:
                    meta["janela"] = janela_nova(f"MausBot {dt.datetime.now():%Y-%m-%d %H:%M:%S} {meta['grupo']}",
                                                 meta["grupo"], cor, [aba])
            except SemFoco as e:
                sys.exit(str(e))
    (run_dir / "tarefa.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(run_dir / f"{n}-{slug(a.nome)}")


def liberar(a) -> None:
    run_dir = pasta_da_tarefa(a.run)
    alvos = [d for d in sorted(run_dir.iterdir()) if d.is_dir() and (d.name.split("-", 1)[0] == a.etapa
                                                                       or d.name.split("-", 1)[-1] == slug(a.etapa))]
    if len(alvos) != 1:
        sys.exit(f"etapa não encontrada (ou ambígua): {a.etapa}")
    if (alvos[0] / "BRIEFING.md").exists():
        sys.exit(f"a etapa {alvos[0].name} já foi liberada")
    escrever_briefing(run_dir, alvos[0], Path(a.briefing).expanduser().read_text(encoding="utf-8"))
    print(alvos[0])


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
    p.set_defaults(f=abrir)
    p = sub.add_parser("etapa")
    p.add_argument("run")
    p.add_argument("nome")
    p.add_argument("--briefing")
    p.add_argument("--modelo")
    p.add_argument("--esforco", choices=ESFORCOS)
    p.add_argument("--cli", choices=["claude", "codex", "agy"])
    p.add_argument("--advisor", help="opus|fable|sonnet, id completo ou off (sem: herda da tarefa)")
    p.set_defaults(f=etapa)
    p = sub.add_parser("liberar")
    p.add_argument("run")
    p.add_argument("etapa")
    p.add_argument("--briefing", required=True)
    p.set_defaults(f=liberar)
    p = sub.add_parser("teste")
    p.set_defaults(f=teste)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
