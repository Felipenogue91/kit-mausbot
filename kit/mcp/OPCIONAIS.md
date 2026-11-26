# MCPs opcionais

O `global.json` do kit vem com três MCPs que servem para todo mundo: `chrome-devtools` (navegador, usado pelo QA), `context7` (documentação de bibliotecas) e `ticktick`. Os dois primeiros rodam por `npx` (precisa do Node.js).

No sistema de origem também rodam estes. Acrescente em `~/.agents/mcp/global.json` só se instalar a ferramenta, e rode `mcp-sync` depois:

```json
"ai-memory": { "type": "http", "url": "http://127.0.0.1:49374/mcp" },
"repowise": { "type": "stdio", "command": "repowise", "args": ["mcp", "--transport", "stdio"] }
```

- **ai-memory**: memória de longo prazo dos agentes (a skill `revisar-memoria` depende dele). O instalador do ai-memory sobe o servidor local na porta 49374.
- **repowise**: mapa do código de cada repositório.

Segredos (tokens de MCP) vão em `~/.agents/mcp/secrets.env`, uma linha `NOME=valor` por segredo, com permissão só para você. O `mcp-sync` troca `${NOME}` pelo valor na hora de gerar a config de cada CLI. Esse arquivo nunca entra em git.

**Windows:** o Claude Code no Windows pede que MCP por `npx` rode dentro de `cmd /c`. O instalador do Windows já grava o `global.json` assim (`"command": "cmd", "args": ["/c", "npx", ...]`).
