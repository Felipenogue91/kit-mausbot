# Andamento do kit (branch feat/kit-v1)

Atualizado a cada unidade. Se o contexto for resumido, comece por aqui.

## Feito
1. Skills generalizadas (prompt-por-modelo, advisor-por-tarefa, debito-tecnico, revisar-memoria), AGENTS.md global como modelo, voz-da-marca vazia, lista de terceiros. Pasta `kit/skills`, `kit/agents`.

## Falta
2. equipe.yaml, automacoes.yaml, prompts 1-4, vault vazio, pasta do Lançador.
3. ticktick-etapas/diario: trava Windows, diário pelo perfil, fuso, fixtures de exemplo, testes passando.
4. ciclo diário próprio (medição 06:15 + trava da Secretária 06:20), com testes.
5. hooks (sh + ps1), mcp-sync (HOME zerado, CLI ausente, Windows), global.json/sync.json.
6. warp-sessao Mac e Windows (pesquisar docs do Warp e citar).
7. instaladores (núcleo Python + instalar.sh, instalar-mac.sh, instalar.ps1), perfil.exemplo.toml, LEIA-ME.md.
8. verificar-dados.sh; teste do instalador em HOME temporário com foto antes/depois; RESULTADO.md.

## Decisões tomadas
- Placeholders: {{NOME}}, {{PROJETOS}}, {{HOME}}, {{FRENTES}} (pedidos) e mais {{FUSO}}, {{IDIOMA}}, {{VAULT}}, {{CHEFE}} (preenchidos pelo instalador a partir do perfil.toml).
- Chief of Staff no kit se chama "Maestro".
- Ferramenta de generalização de uso único fica fora do repo (tem os termos literais).
- Foto do HOME real "antes" tirada em 26/11 ~15:15, fora do repo (pasta da tarefa).
