# Andamento do kit (branch feat/kit-v1)

Atualizado a cada unidade. Se o contexto for resumido, comece por aqui.

## Feito
1. Skills generalizadas (prompt-por-modelo, advisor-por-tarefa, debito-tecnico, revisar-memoria), AGENTS.md global como modelo, voz-da-marca vazia, lista de terceiros. Pasta `kit/skills`, `kit/agents`.

2. equipe.yaml, automacoes.yaml, prompts 1-4, vault vazio (`kit/vault`), Lançador (`kit/lancador`), QA (`kit/qa`).
3. TickTick (`kit/ticktick`): trava com msvcrt no Windows, diário e fuso pelo perfil, processo solto no Windows, comando `conferir`, fixtures de exemplo. 114 testes ok.
4. Ciclo diário (`kit/ciclo`): medição própria por git + projeto.toml, check-ins, briefing; trava da Secretária lendo ticktick-listas.json. 21 testes ok.

5. Hooks (`kit/hooks`: onde-estamos .sh/.ps1, adaptadores do agy .sh/.ps1) e MCP (`kit/bin/mcp-sync` sem quebrar em HOME zerado ou CLI ausente; `kit/mcp/global.json` com npx e {{HOME}}; sync.json sem projetos do dono).

## Falta
6. warp-sessao Mac e Windows (pesquisar docs do Warp e citar).
7. instaladores (núcleo Python + instalar.sh, instalar-mac.sh, instalar.ps1), perfil.exemplo.toml, LEIA-ME.md.
8. verificar-dados.sh; teste do instalador em HOME temporário com foto antes/depois; RESULTADO.md.

## Decisões tomadas
- Placeholders: {{NOME}}, {{PROJETOS}}, {{HOME}}, {{FRENTES}} (pedidos) e mais {{FUSO}}, {{IDIOMA}}, {{VAULT}}, {{CHEFE}} (preenchidos pelo instalador a partir do perfil.toml).
- Chief of Staff no kit se chama "Maestro".
- Ferramenta de generalização de uso único fica fora do repo (tem os termos literais).
- Foto do HOME real "antes" tirada em 26/11 ~15:15, fora do repo (pasta da tarefa).
