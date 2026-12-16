"""Uma conexão iniciada pela máquina de teste no loopback do contêiner."""
import base64
import subprocess
import sys

cmd = "$ProgressPreference='SilentlyContinue';[Console]::OutputEncoding=[Text.UTF8Encoding]::new($false);\n" + sys.stdin.read()
linha = base64.b64encode(cmd.encode("utf-16le")) + b"\n"
with subprocess.Popen(["docker", "exec", "-i", "kit-wsl2", "timeout", "65",
                       "nc", "-l", "127.0.0.1", "17631"],
                      stdin=subprocess.PIPE, stdout=subprocess.PIPE) as p:
    p.stdin.write(linha)
    p.stdin.flush()
    saida = p.stdout.readline()
    if not saida:
        raise SystemExit("Sem resposta do Windows")
    print(base64.b64decode(saida, validate=False).decode("utf8").replace("\x00", ""))
