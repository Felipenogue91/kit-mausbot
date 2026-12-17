#!/usr/bin/env python3
"""Conferência somente leitura. Uma linha por item e falha para cada requisito ausente."""
import argparse
import json
import os
import platform
import re
import subprocess
import time
from pathlib import Path


def executa(*args):
    try:
        p = subprocess.run(args, capture_output=True, text=True, timeout=40)
        return p.stdout.strip() if p.returncode == 0 else None
    except (OSError, UnicodeError, subprocess.TimeoutExpired):
        return None


def conferir(maquina=False, windows=None):
    erros = []
    binario = Path.home()/".local/bin"

    def item(nome, ok, acao, pessoa=False):
        if ok:
            print(f"ok | {nome}")
        else:
            print("depende da pessoa" if pessoa else "falta", nome, acao, sep=" | ")
            erros.append(nome)

    reparar = "Repita instalar.ps1 no Windows ou bash instalar.sh --maquina no Ubuntu."
    wsl = "microsoft" in platform.release().lower()
    if wsl or windows is not None:
        item("WSL2", "wsl2" in platform.release().lower(), reparar)
        item("relógios Windows e Ubuntu", windows is not None and abs(time.time()-windows) <= 60,
             "Sincronize a hora do Windows, reinicie e use conferir.ps1.")
        item("interface gráfica", os.getenv("DISPLAY") or os.getenv("WAYLAND_DISPLAY"), reparar)
        item("serviços após sair", executa("loginctl", "show-user", str(os.getuid()), "-p", "Linger", "--value") == "yes", reparar)
    item("usuário comum", os.getuid() != 0, "Use a conta pessoal do Ubuntu.")
    for cmd in ["node", "npm", "git", "ansible-playbook", "openmausbot"]:
        versao = executa(cmd, "--version")
        ok = bool(versao)
        if cmd in ("node", "openmausbot"):
            match = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)", versao or "")
            minimo = (24, 14, 0) if cmd == "node" else (0, 1, 208)
            ok = match and tuple(map(int, match.groups())) >= minimo
        item(cmd, ok, reparar)
    item("Python e YAML", executa("python3", "-c", "import yaml,tomllib") is not None, reparar)
    item("áudio", executa("dpkg-query", "-W", "-f=${Status}", "libasound2t64") == "install ok installed", reparar)
    item("MausBot", os.access("/opt/OpenMausBot/openmausbot", os.X_OK), reparar)
    if not maquina:
        cfg = Path.home()/".config/kit-mausbot"
        try:
            registro = json.loads((cfg/"instalado.json").read_text())
            arquivos = registro["arquivos"]
            completo = bool(arquivos) and all(Path(p).exists() for p in arquivos)
        except (OSError, ValueError, KeyError, TypeError):
            completo = False
            registro = {}
        item("arquivos do kit", completo and (cfg/"perfil.toml").is_file(), "Repita bash instalar.sh.")
        if registro.get("agendamento"):
            item("ciclo diário", executa("systemctl", "--user", "is-active", "kit-ciclo-diario.timer") == "active", "Confira o agendamento do usuário.")
        item("memória", executa("ai-memory", "doctor") is not None, "Confira ai-memory setup no Ubuntu.")
        try:
            fonte = json.loads((Path.home()/".agents/mcp/global.json").read_text())
            memoria = bool(fonte["mcpServers"]["ai-memory"])
        except (OSError, ValueError, KeyError, TypeError):
            memoria = False
        alinhado = executa(str(binario/"mcp-sync"), "--check") is not None
        item("conectores", memoria and alinhado, "Confira ai-memory na fonte compartilhada e rode mcp-sync no Ubuntu.")
        equipe = cfg/"equipe-mausbot.yaml"
        item("equipe", equipe.is_file() and executa("openmausbot", "team", "apply", str(equipe), "--check") is not None,
             "Confira o plano da equipe e o resultado no app.")
        item("TickTick", executa(str(binario/"ticktick-etapas"), "conferir") is not None,
             "Confira a autorização e a lista de tarefas.", True)
        try:
            estado = json.loads((cfg/"receita-estado.json").read_text())
        except (OSError, ValueError):
            estado = {}
        # O aplicativo pode estar saudável e listar um motor antes do login.
        try:
            diagnostico = json.loads(executa("openmausbot", "doctor", "--json") or "null")
        except ValueError:
            diagnostico = None
        confirmado = isinstance(estado, dict) and estado.get("ia_conectada") is True
        saudavel = isinstance(diagnostico, dict) and diagnostico.get("ok") is True
        item("IA", confirmado and saudavel,
             "Confirme o login no MausBot, registre ia_conectada e confira o comando oficial.", True)
        for etapa in ("rotinas", "celular"):
            item(etapa, isinstance(estado, dict) and estado.get(etapa) is True,
                 "Confirme pela tela no passo da receita e registre a confirmação.", True)
    else:
        print("depende da pessoa | IA | Abra o MausBot e conecte sua conta. Só a máquina foi avaliada.")
    return int(bool(erros))


if __name__ == "__main__":
    os.environ["PATH"] = str(Path.home()/".local/bin") + os.pathsep + os.environ.get("PATH", "")
    parser = argparse.ArgumentParser()
    parser.add_argument("--maquina", action="store_true")
    parser.add_argument("--windows", type=int)
    raise SystemExit(conferir(**vars(parser.parse_args())))
