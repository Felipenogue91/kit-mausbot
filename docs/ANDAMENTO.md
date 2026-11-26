# Andamento do kit (branch feat/kit-v1)

Atualizado a cada unidade. Se o contexto for resumido, comece por aqui.

## Feito
1. Skills generalizadas (prompt-por-modelo, advisor-por-tarefa, debito-tecnico, revisar-memoria), AGENTS.md global como modelo, voz-da-marca vazia, lista de terceiros. Pasta `kit/skills`, `kit/agents`.

2. equipe.yaml, automacoes.yaml, prompts 1-4, vault vazio (`kit/vault`), Lançador (`kit/lancador`), QA (`kit/qa`).
3. TickTick (`kit/ticktick`): trava com msvcrt no Windows, diário e fuso pelo perfil, processo solto no Windows, comando `conferir`, fixtures de exemplo. 114 testes ok.
4. Ciclo diário (`kit/ciclo`): medição própria por git + projeto.toml, check-ins, briefing; trava da Secretária lendo ticktick-listas.json. 21 testes ok.

5. Hooks (`kit/hooks`: onde-estamos .sh/.ps1, adaptadores do agy .sh/.ps1) e MCP (`kit/bin/mcp-sync` sem quebrar em HOME zerado ou CLI ausente; `kit/mcp/global.json` com npx e {{HOME}}; sync.json sem projetos do dono).

6. warp-sessao (`kit/warp`): Linux como antes; Mac e Windows com uma janela por tarefa (Launch Configuration com tab_groups) e etapa por Tab Config na janela focada pelo título; nunca digita. 12 testes ok. Trava sem regras do dono e com regras extras por arquivo.
7. Instaladores: núcleo `kit/instalar.py` + `instalar.sh`, `instalar-mac.sh`, `instalar.ps1` (`--sem-agendar`, `--desagendar`, prefixo kit-), `kit-status`, LEIA-ME.md. 8 testes do kit (três ramos de sistema em HOME temporário).
8. `verificar-dados.sh` (termos codificados, arquivos + histórico + autor/committer). shellcheck limpo; pwsh 7.7 portátil: 0 erros de sintaxe, PSScriptAnalyzer sem Error; .ps1 com BOM.

9. Teste final do instalador Linux em HOME temporário (duas rodadas, idempotente) com foto antes/depois do HOME real: nada mudou. Varredura final limpa. Relatório completo no RESULTADO.md da tarefa (fora do repo).

## Falta (decisão ou máquina do dono)
- Testar Mac e Windows numa máquina de verdade (só verificação estática e testes simulados aqui).
- Push/remoto e merge na main: decisão do dono.

## Decisões tomadas
- Placeholders: {{NOME}}, {{PROJETOS}}, {{HOME}}, {{FRENTES}} (pedidos) e mais {{FUSO}}, {{IDIOMA}}, {{VAULT}}, {{CHEFE}} (preenchidos pelo instalador a partir do perfil.toml).
- Chief of Staff no kit se chama "Maestro".
- Ferramenta de generalização de uso único fica fora do repo (tem os termos literais).
- Fotos do HOME real ficam fora do repo (pasta da tarefa, foto/). O ~/.claude.json muda sozinho com a sessão do Claude Code (pluginUsage do plugin do Warp): conferido por impressão digital de chaves.
