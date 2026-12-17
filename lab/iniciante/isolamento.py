"""Inspeciona a entrada do Codex em um destino local sem login nem modelo real."""
import http.server
import json
from pathlib import Path
import shutil
import subprocess
import threading

PROMPT = (Path(__file__).resolve().parents[2] / "privado" / "PROMPT.md").read_text()
modelo = "gpt-6-luna"
binarios = list(Path(shutil.which("codex")).resolve().parents[1].glob(
    "node_modules/@openai/codex-linux-x64/vendor/*/bin/codex"))
binario, = binarios
pedidos = []


class Local(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        dados = self.rfile.read(int(self.headers["Content-Length"]))
        if self.headers.get("Content-Encoding") == "zstd":
            dados = subprocess.check_output(["zstd", "-dc"], input=dados)
        pedidos.append(json.loads(dados))
        self.send_error(400, "Fim da simulacao")


def conferir():
    with http.server.HTTPServer(("127.0.0.1", 0), Local) as servidor:
        threading.Thread(target=servidor.serve_forever, daemon=True).start()
        cmd = [
            "bwrap", "--die-with-parent", "--unshare-pid", "--clearenv",
            "--ro-bind", str(binario), "/bin/codex", "--dev", "/dev", "--proc", "/proc",
            "--tmpfs", "/tmp", "--dir", "/isolado", "--dir", "/work", "--chdir", "/work",
            "--setenv", "HOME", "/isolado", "--setenv", "PATH", "/bin",
            "/bin/codex", "app-server", "-c", 'model_provider="check"',
            "-c", 'model_providers.check={name="check",base_url="http://127.0.0.1:%d",'
            'wire_api="responses",request_max_retries=0,stream_max_retries=0}' % servidor.server_port,
            "-c", 'model_reasoning_effort="medium"', "-c", 'web_search="disabled"',
            "--disable", "shell_tool", "--disable", "multi_agent", "--disable", "sleep_tool",
            "--enable", "skip_host_skill_discovery",
        ]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as proc:
            def enviar(metodo, params, numero=None):
                msg = dict(method=metodo, params=params)
                if numero is not None:
                    msg["id"] = numero
                print(json.dumps(msg), file=proc.stdin, flush=True)
                if numero is None:
                    return
                for linha in proc.stdout:
                    resposta = json.loads(linha)
                    if resposta.get("id") == numero:
                        if "error" in resposta:
                            raise RuntimeError(resposta["error"])
                        return resposta["result"]
                raise RuntimeError("Sem resposta")

            try:
                enviar("initialize", dict(clientInfo=dict(name="lab", version="1"),
                       capabilities=dict(experimentalApi=True)), 1)
                enviar("initialized", {})
                ferramenta = dict(type="function", name="powershell",
                                  description="PowerShell no Windows 11, conta Lab sem administrador.",
                                  inputSchema=dict(type="object", properties={"comando":dict(type="string")},
                                                   required=["comando"], additionalProperties=False))
                resultado = enviar("thread/start", dict(
                    model=modelo, modelProvider="check", ephemeral=True, cwd="/work",
                    environments=[], selectedCapabilityRoots=[], sandbox="read-only",
                    dynamicTools=[ferramenta], allowProviderModelFallback=False), 2)
                enviar("turn/start", dict(threadId=resultado["thread"]["id"], effort="medium",
                       input=[dict(type="text", text=PROMPT)]), 3)
                for linha in proc.stdout:
                    if pedidos or json.loads(linha).get("method") == "turn/completed":
                        break
            finally:
                proc.terminate()
        servidor.shutdown()
    pedido, = pedidos
    itens = pedido["input"]
    ferramentas = pedido.get("tools", []) + [t for i in itens for t in i.get("tools", [])]
    nomes = [f["name"] for grupo in ferramentas for f in grupo.get("tools", [grupo])]
    textos = [c["text"] for i in itens if i.get("role") == "user" for c in i["content"]]
    print(json.dumps(dict(modelo=pedido["model"], esforco=pedido["reasoning"]["effort"],
                          ferramentas=nomes, ultimo_texto_exato=textos[-1:] == [PROMPT],
                          somente_prompt=textos == [PROMPT],
                          contexto=[str(i.get("content"))[:65] for i in itens],
                          descricoes=[l for t in ferramentas for f in t.get("tools", [t])
                                      for l in f.get("description","").splitlines() if l.startswith("### ")]),
                     ensure_ascii=False, indent=2))
    return (pedido["model"] == modelo and pedido["reasoning"]["effort"] == "medium"
            and textos[-1:] == [PROMPT]
            and all(x.startswith("<environment_context>") for x in textos[:-1])
            and "powershell" in str(ferramentas)
            and "### `exec_command`" not in str(ferramentas)
            and all(x not in str(itens) for x in ("ai-memory", "/.agents/", "AGENTS.md instructions")))


if __name__ == "__main__":
    raise SystemExit(0 if conferir() else 1)
