"""Servidor de uma ferramenta. Sem acesso ao ambiente do Claude na chamada da VM."""
import json
import socket
import sys

for line in sys.stdin:
    req = json.loads(line)
    if "id" not in req:
        continue
    method = req["method"]
    reply = {"jsonrpc": "2.0", "id": req["id"]}
    if method == "initialize":
        result = {"protocolVersion": req["params"]["protocolVersion"], "capabilities": {"tools": {}},
                  "serverInfo": {"name": "windows", "version": "1.0"}}
    elif method == "tools/list":
        result = {"tools": [{"name": "powershell", "description": "PowerShell no Windows 11 da pessoa, conta comum. Cada chamada começa na pasta pessoal e espera até 35 s.",
                             "inputSchema": {"type": "object", "properties": {"comando": {"type": "string"}}, "required": ["comando"]}}]}
    elif method == "tools/call" and req["params"]["name"] == "powershell":
        with socket.socket(socket.AF_UNIX) as s:
            s.connect("/canal/socket")
            s.sendall(json.dumps(req["params"]["arguments"]["comando"]).encode() + b"\n")
            result = {"content": [{"type": "text", "text": json.loads(s.makefile().readline())}]}
    elif method == "ping":
        result = {}
    else:
        reply["error"] = {"code": -32601, "message": "Método desconhecido"}
    if "error" not in reply:
        reply["result"] = result
    print(json.dumps(reply), flush=True)
