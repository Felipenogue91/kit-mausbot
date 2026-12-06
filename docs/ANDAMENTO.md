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

## v2: coerência com o manual do sistema de origem (2026-12-06)

Feito, um commit por unidade, testes e `verificar-dados.sh` limpos a cada uma:
1. Skills (9f84a13): Fable na mesma cota do plano e na mesma janela de 5 horas, sem crédito extra (só gasta uma fatia maior), inclusive na tabela do advisor; catálogo de modelos sem o Gemini 4 Argon e com o GPT-6 Astra; `revisar-memoria` sem modelo fixo de resumo.
2. Warp (3dae5bb): cor da aba pelo programa (verde Codex, azul agy, amarelo Claude Code; `--cor` vale para todas as abas da tarefa), com 2 testes novos (14 no total); README com arquivos da etapa, como poupar contexto e o que o kit ainda não traz.
3. Equipe (37778f3): chefe em Sonnet 5.5 alto para conversar (recomenda o Opus no Warp); campo `mcps` por bot; regras de conversa (uma recomendação por vez, chat novo perto de 150 mil tokens) e memória datada em `memory/<assunto>.md`; Content Intelligence e SEO sob demanda, SEO com rotina mensal; BRAIN em três passos.
4. Automações (63c1a21): briefing da semana (segunda 07:10), boa noite (21:30, pausada) e conferência de SEO (dia 5, pausada); os seis campos das instruções, `[quiet]` e silêncio das 22:00 às 07:00. 9 automações.
5. Documentação (c4cd602): manual genérico `docs/COMO-FUNCIONA.md`; LEIA-ME, AGENTS.md (tarefa nova = sessão nova), prompt 4 (contas extras fora do kit), MCPs por bot no app, vault em três passos e estado da nota, limite de 3 itens da medição no README do ciclo.

Fica para o dono decidir:
- Portar para o kit: contas extras e rodízio, vigia e passagem, paralelo e juntar, `warp-sessao mensagem` e `reabrir`, trava também no Codex.
- `aprovacao: full` do chefe no `equipe.yaml` (o manual trata "acesso total" como descrição velha; o autoApprove já está desligado nele).
