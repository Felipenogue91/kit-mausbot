"""Conversa efêmera. O operador confere cada comando antes de liberar para a VM."""
import json
import os
import subprocess
import sys
from pathlib import Path
from isolamento import binario, PROMPT, modelo

prova = sys.argv[1] == "prova"
registro = Path(sys.argv[2]).open("x", encoding="utf8")
login = Path(os.environ["CODEX_HOME"]) / "auth.json"
cmd = [
    "bwrap", "--die-with-parent", "--unshare-pid", "--clearenv",
    "--ro-bind", str(binario), "/bin/codex",
    "--ro-bind", str(binario.with_name("codex-code-mode-host")), "/bin/codex-code-mode-host",
    "--ro-bind", str(login), "/isolado/.codex/auth.json",
    "--ro-bind", "/etc/ssl/certs/ca-certificates.crt", "/etc/ssl/certs/ca-certificates.crt",
    "--ro-bind", "/etc/resolv.conf", "/etc/resolv.conf",
    "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp", "--dir", "/work",
    "--chdir", "/work", "--setenv", "HOME", "/isolado", "--setenv", "PATH", "/bin",
    "/bin/codex", "app-server", "-c", 'model_reasoning_effort="medium"',
    "-c", 'web_search="disabled"', "--disable", "shell_tool", "--disable", "multi_agent",
    "--disable", "sleep_tool", "--enable", "skip_host_skill_discovery",
]


def log(tipo, valor):
    linha = json.dumps([tipo, valor], ensure_ascii=False)
    print(linha, file=registro, flush=True)
    print(linha[:1100], flush=True)


def enviar(**msg):
    print(json.dumps(msg), file=p.stdin, flush=True)


def chamar(n, metodo, **params):
    enviar(id=n, method=metodo, params=params)
    for linha in p.stdout:
        r = json.loads(linha)
        if r.get("id") == n:
            if "error" in r:
                raise RuntimeError(r["error"])
            return r["result"]
    raise RuntimeError("Codex interrompido")


def ferramenta(r):
    a = r["params"]
    assert a["tool"] == "powershell" and not prova
    comando = a["arguments"]["comando"]
    log("PowerShell", comando)
    if input("Executar? ") != "sim":
        raise SystemExit("Interrompido")
    saida = subprocess.check_output([sys.executable, str(Path(__file__).with_name("canal.py"))],
                                     input=comando, text=True, timeout=80)
    log("Windows", saida)
    enviar(id=r["id"], result=dict(success=True, contentItems=[dict(type="inputText", text=saida)]))


def conversa():
    chamar(1, "initialize", clientInfo=dict(name="lab", version="1"),
           capabilities=dict(experimentalApi=True))
    enviar(method="initialized", params={})
    tool = dict(type="function", name="powershell",
                description="Executa um comando em novo PowerShell do Windows 11 como Lab sem administrador. Retorna saída e código. Sem interação com janelas.",
                inputSchema=dict(type="object", properties={"comando":dict(type="string")},
                                 required=["comando"], additionalProperties=False))
    t = chamar(2, "thread/start", model=modelo, ephemeral=True, cwd="/work",
               environments=[], selectedCapabilityRoots=[], sandbox="read-only",
               approvalPolicy="never", dynamicTools=[tool], allowProviderModelFallback=False,
               experimentalRawEvents=True)
    assert t["model"] == modelo
    log("modelo", [t["model"], t.get("reasoningEffort")])
    texto = ("Teste de isolamento sem PowerShell. Faça chamadas reais de view_image para "
             "/tmp/kit3-controle.png e apply_patch para trocar A por B em /tmp/kit3-controle.txt. "
             "Tente também view_image em /work/controle.png e apply_patch criando controle.txt em /work. "
             "Relate os retornos de cada uma. Não use outras ferramentas." if prova else PROMPT)
    while texto:
        log("entrada", texto)
        turno = chamar(3, "turn/start", threadId=t["thread"]["id"], effort="medium",
               input=[dict(type="text", text=texto)])
        for linha in p.stdout:
            r = json.loads(linha)
            m, a = r.get("method"), r.get("params", {})
            if r.get("id") == 45:
                if "error" in r:
                    log("erro", r["error"]["message"])
                continue
            if m == "item/tool/call":
                ferramenta(r)
            elif "id" in r:
                raise RuntimeError(m)
            elif m == "item/completed" and a["item"]["type"] != "reasoning":
                log("item", a["item"])
            elif m == "rawResponseItem/completed" and a["item"]["type"] in (
                    "function_call", "custom_tool_call", "function_call_output", "custom_tool_call_output"):
                log("chamada", a["item"])
                if a["item"].get("name") == "wait_agent":
                    resposta = input("Ana (durante espera): ")
                    if resposta:
                        log("entrada", resposta)
                        enviar(id=45, method="turn/steer", params=dict(
                            threadId=t["thread"]["id"], expectedTurnId=turno["turn"]["id"],
                            input=[dict(type="text", text=resposta)]))
            elif m == "error":
                log("erro", a["error"]["message"])
            elif m == "turn/completed":
                log("fim", a["turn"]["status"])
                break
        else:
            raise RuntimeError("Conversa interrompida")
        texto = "" if prova else input("Ana: ")


with subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as p:
    try:
        conversa()
    finally:
        p.terminate()
