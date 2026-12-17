"""Conversa isolada. O operador só autoriza ou interrompe cada chamada."""
import json
import os
from pathlib import Path
import selectors
import shutil
import socket
import subprocess
import sys
import tempfile
import time

lab = Path(__file__).resolve().parent
model = "claude-sonnet-5-5"
auth = json.loads((Path.home()/".agents/contas/eni/claude/.credentials.json").read_text())["claudeAiOauth"]
if auth["expiresAt"]/1000 - time.time() < 7200:
    sys.exit("Renove o acesso temporário.")
env = {"HOME": "/isolado", "PATH": "/usr/bin:/bin", "CLAUDE_CODE_OAUTH_TOKEN": auth["accessToken"]}
config = {"mcpServers": {"windows": {"command": "/usr/bin/env", "args": ["-i", "/usr/bin/python3", "-I", "/ponte.py"]}}}
log = Path(sys.argv[1]).open("x", encoding="utf8")


def registrar(tipo, valor):
    linha = json.dumps([time.time(), tipo, valor], ensure_ascii=False)
    if env["CLAUDE_CODE_OAUTH_TOKEN"] in linha:
        raise SystemExit("Interrompido por segurança")
    print(linha, file=log, flush=True)


def enviar(texto):
    registrar("pessoa", texto)
    msg = {"type": "user", "message": {"role": "user", "content": texto}}
    p.stdin.write((json.dumps(msg) + "\n").encode())


with tempfile.TemporaryDirectory() as tmp, socket.socket(socket.AF_UNIX) as sock:
    sock.bind(tmp + "/socket")
    sock.listen()
    cmd = ["bwrap", "--die-with-parent", "--unshare-pid", "--ro-bind", "/usr", "/usr",
           "--symlink", "usr/bin", "/bin", "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64",
           "--ro-bind", "/etc/ssl", "/etc/ssl", "--ro-bind", "/etc/resolv.conf", "/etc/resolv.conf",
           "--ro-bind", os.path.realpath(shutil.which("claude")), "/claude",
           "--ro-bind", str(lab/"ponte.py"), "/ponte.py", "--ro-bind", tmp, "/canal",
           "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp", "--dir", "/isolado",
           "--dir", "/work", "--chdir", "/work", "/claude", "-p", "--model", model, "--effort", "high",
           "--tools", "", "--strict-mcp-config", "--mcp-config", json.dumps(config),
           "--allowedTools", "mcp__windows__powershell", "--setting-sources", "", "--no-session-persistence",
           "--input-format", "stream-json", "--output-format", "stream-json", "--verbose"]
    registrar("isolamento", cmd[1:5] + cmd[6:17] + cmd[cmd.index("--dev"):])
    with subprocess.Popen(cmd, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, bufsize=0) as p:
        sel = selectors.DefaultSelector()
        for canal in (sock, p.stdout, p.stderr):
            sel.register(canal, selectors.EVENT_READ)
        enviar("Use PowerShell para mostrar usuário, se é administrador e hora UTC." if len(sys.argv)>2 else Path("privado/PROMPT.md").read_text())
        try:
            while True:
                canal = sel.select()[0][0].fileobj
                if canal is sock:
                    with sock.accept()[0] as c:
                        comando = json.loads(c.makefile().readline())
                        registrar("pedido", comando)
                        print(comando, flush=True)
                        if input("Liberar? ") != "s":
                            break
                        r = subprocess.run([sys.executable, str(lab/"canal.py")], input=comando, text=True, capture_output=True)
                        saida = r.stdout or r.stderr
                        registrar("retorno", saida)
                        print(saida[:190], flush=True)
                        c.sendall(json.dumps(saida).encode()+b"\n")
                    continue
                linha = canal.readline()
                if not linha:
                    if canal is p.stdout:
                        break
                    sel.unregister(canal)
                    continue
                if canal is p.stderr:
                    registrar("aviso", linha.decode())
                    continue
                evento = json.loads(linha)
                registrar("claude", evento)
                tipo = evento["type"]
                if evento.get("subtype") == "init":
                    print({k:evento.get(k) for k in ("model","tools","mcp_servers")}, flush=True)
                    if evento["model"] != model or evento["tools"] != ["mcp__windows__powershell"] or any(x["path"] != "builtin" for x in evento.get("plugins", [])):
                        break
                if tipo == "assistant":
                    for bloco in evento["message"]["content"]:
                        if bloco["type"] == "text":
                            print(bloco["text"], flush=True)
                if tipo == "result":
                    if evento.get("is_error"):
                        print(evento.get("result"))
                        break
                    resposta = input("Pessoa: ")
                    if not resposta:
                        break
                    enviar(resposta)
        finally:
            p.terminate()
