# Sessões de código no Warp: manual

Manual de quem abre sessões de código no Warp de {{NOME}} (o bot Dev; {{CHEFE}} em caso de necessidade).

## Por que no Warp
O trabalho de código roda no Warp, na pasta do projeto. Ali carregam os MCPs do projeto, os plugins, os hooks e o CLAUDE.md/AGENTS.md. Dentro do MausBot, os bots rodam sem nada disso. O MausBot fica com a conversa, a coordenação e a conferência.

## Janelas e abas
- Linux: duas janelas do Warp, a de {{NOME}} (manual) e UMA do MausBot. Tarefa nova vira grupo de abas novo nessa janela.
- Mac e Windows: uma janela por tarefa, já com o grupo, a cor e as abas (sem digitar nada). Etapa nova entra na janela da tarefa; se ela foi fechada, a etapa abre numa janela nova com o mesmo grupo.
- Tarefa em etapas (pesquisa, análise, plano…): um grupo com uma aba por etapa.
- Cor da aba pelo programa: verde no Codex, azul no agy, amarelo no Claude Code. Etapa em outro programa ganha a cor dele. `--cor` fixa uma cor para todas as abas da tarefa.

## Lançador `warp-sessao` (`~/.local/bin/warp-sessao`, no Windows `warp-sessao.cmd`)
- `warp-sessao abrir --grupo "Tema" --pasta <projeto> [--etapas a,b,c] [--briefing <etapa1.md>] --modelo <apelido ou id> [--esforco low|medium|high|xhigh|max] [--advisor opus|fable|sonnet] [--cli claude|codex|agy] [--modo plan|auto|accept-edits] [--sem-confirmacao | --com-confirmacao] [--cor green|blue|yellow|red|…]`. Imprime a pasta da tarefa em ~/Workspace/runs/<data>-<slug>/ (subpastas <n>-<etapa>/).
- `warp-sessao etapa <pasta-da-tarefa> <nome> [--briefing] [--modelo] [--esforco] [--cli] [--advisor A|off]`: aba nova no fim do grupo. O que não vier herda da tarefa.
- `warp-sessao liberar <pasta-da-tarefa> <n ou nome> --briefing <arq.md>`: escreve o BRIEFING.md e a aba que esperava começa.
- `warp-sessao teste`: tarefas de mentira, não gasta sessão (feche as abas depois).
- Apelidos: fable, opus, sonnet, haiku (claude); sol, astra (codex); neon, hydrogen, carbon, orquestrador (agy). Também aceita o id completo (ex.: `gpt-6.1-terra`, `gpt-6-luna`). O Argon saiu do agy em 30/11/2026. Sem --modelo e sem --cli = claude-opus-5-5. --modo só no agy. O advisor só vale no Claude Code; use sempre o flag, nunca o `/advisor` dentro da sessão (ele grava como padrão global).
- O lançador acrescenta sozinho o contrato de entrega (RESULTADO.md e PRONTO). Não repita isso no briefing.

## Escolha do modelo (obrigatória)
- Toda sessão nova passa antes pela janela de escolha (programa, modelo, esforço e, no Claude Code, advisor), mesmo quando a ideia de abrir a sessão foi sua. Só pula quando {{NOME}} já disse o modelo no pedido.
- A janela é a página `~/.agents/warp/escolher-modelo.html`, mostrada no chat como página. Troque só o objeto REC do topo (recomendação e motivo). A caixa de botões comum não serve: não filtra a segunda lista pela primeira e não volta depois de respondida.
- A recomendação padrão é o Opus. Todos os modelos do Claude Code, Fable inclusive, rodam na mesma cota do plano e na mesma janela de 5 horas, sem crédito extra. O Fable gasta uma fatia maior dessa cota e entra quando a qualidade a mais compensa.
- Etapa que muda de modelo passa pela mesma escolha. Rotina de fundo e bot do MausBot já têm modelo próprio.
- O briefing segue a skill `~/.agents/skills/prompt-por-modelo` (SKILL.md, depois só fornecedores/<f>.md e modelos/<m>.md na seção do esforço). O advisor segue a `~/.agents/skills/advisor-por-tarefa`.

## Fluxo
1. Abrir com a etapa 1.
2. Esperar o PRONTO da etapa, com prazo.
3. Ler só o RESULTADO.md e conferir contra o que foi pedido (contagens, testes ou hashes).
4. Escrever o briefing da próxima etapa e liberar.
Sem PRONTO até o prazo: avise {{NOME}} (Warp fechado ou computador suspenso).

## Arquivos de cada etapa
Cada etapa tem a pasta `<n>-<etapa>/` dentro da pasta da tarefa:
- `BRIEFING.md`: o que a sessão lê. Sai da skill `prompt-por-modelo`, com objetivo, motivo, material com caminhos, o que pode sem perguntar, o que pede ok e o critério de pronto.
- Arquivo de estado: a cada unidade concluída, a sessão atualiza `docs/estado/<branch>.md` no repositório (regra do `AGENTS.md` global) ou o `ESTADO.md` da etapa quando trabalha fora de um repositório. Se a sessão parar no meio, outra continua só com ele.
- `RESULTADO.md`: o que foi feito, onde está (caminhos, branch, commits), o que ficou de fora ou falhou (com a saída real dos testes) e as decisões de {{NOME}}. É o único arquivo que o MausBot lê.
- `PRONTO`: criado por último, com `ok` ou `bloqueado`.

## Como poupar contexto
- Tarefa nova = sessão nova. Etapa nova recebe só o que precisa da anterior (o caminho do RESULTADO.md dela), não a conversa inteira.
- Num chat grande do MausBot, ao mudar de assunto ou passar de uns 150 mil tokens, {{CHEFE}} sugere um chat novo com resumo e espera o aceite.
- Claude Code (opcional): `"autoCompactWindow": 200000` em `~/.claude/settings.json` antecipa a compactação para perto de 167 mil tokens.
- Codex (opcional): `service_tier = "default"` em `~/.codex/config.toml` poupa cota; `approvals_reviewer = "auto_review"` deixa o revisor automático responder aos pedidos de permissão.
- Na sessão manual, quem decide o `/clear` é {{NOME}}.

## Pasta certa por assunto
- Projetos ficam em `{{PROJETOS}}`. Nunca em ~/Workspace solto, nunca em ~ (o lançador recusa a pasta pessoal).
- Assunto novo sem pasta: crie um worktree novo (feat/<slug>) a partir do repo principal. Nunca mexa no main de um repo que tem worktree ativo de outra tarefa.

## Cuidados
- Tarefa do Claude Code aberta num worktree próprio (não o checkout principal, branch que não é main/master) roda sem pedir permissão, com a trava `bin/trava-sem-confirmacao.py` (gancho que bloqueia push, PR/merge no GitHub, deploy, publicar pacote, apagar container ou volume, Supabase em produção e parar serviço). `--com-confirmacao` força pedir permissão. Repo principal, Codex e agy continuam pedindo, a menos que venha `--sem-confirmacao`. Por isso: trabalho de código numa tarefa nova = crie o worktree antes de abrir a sessão. Regras suas a mais: `~/.config/kit-mausbot/trava-extra.txt`.
- Pasta nova trava o Claude Code na pergunta "confia nesta pasta?". Abra o Claude Code uma vez em `{{PROJETOS}}` e confie: as subpastas herdam.
- Para matar uma aba, use o PID (`kill PID`, no Windows `Stop-Process -Id PID`): procurar pelo texto do comando mata o próprio shell.
- Teste de Claude feito de dentro do MausBot herda variáveis que escondem ferramentas: no Linux e no Mac use `env -i`.

## Como funciona em cada sistema (para depurar)
Fontes: docs.warp.dev, páginas "Warp URI Scheme", "Tab Configs", "Launch Configurations (Legacy)", "File and folder locations" e "Keyboard Shortcuts" (lidas em 26/11/2026).

| | Linux | Mac | Windows |
|---|---|---|---|
| Pasta das configs | `~/.local/share/warp-terminal/` | `~/.warp/` | `%APPDATA%\warp\Warp\data\` |
| Abrir URI | `xdg-open` | `open` | `Start-Process` (os.startfile) |
| Tarefa nova | aba por Tab Config + grupo pela paleta (ydotool) na janela do MausBot | janela nova por Launch Configuration com `tab_groups` | igual ao Mac |
| Achar a janela | wmctrl/xdotool (Warp em XWayland) | AppleScript + System Events (pede Acessibilidade) | user32 (EnumWindows/SetForegroundWindow) pelo PowerShell |
| Comando da aba | bash | zsh/bash, briefing inteiro por `$(cat)` | PowerShell, prompt curto apontando para o BRIEFING.md |
| Testado | sim, no sistema de origem | não | não |

- O Warp não roda comando pela URI nem controla aba já aberta: o comando vai na Tab Config ou na Launch Configuration, e a Tab Config abre na janela ativa (`?new_window=true` abriria em outra).
- Linux: as teclas só saem se a janela ativa for a do MausBot; o id dela fica em `~/.local/state/mausbot-warp/janela`. O ydotool não digita acento nem emoji, então nomes de grupo criados pela paleta ficam sem acento. Precisa de `wmctrl`, `xdotool` e `ydotool` (com o serviço `ydotoold` rodando).
- Mac: na primeira vez, o macOS pergunta se o app que roda o MausBot pode controlar o computador (Ajustes > Privacidade e Segurança > Acessibilidade). Sem isso, a tarefa abre, mas a etapa nova cai numa janela nova.

## O que o kit ainda não traz (existe no sistema de origem)
O lançador do kit tem `abrir`, `etapa`, `liberar` e `teste`. O sistema de onde o kit saiu tem mais peças, que ficaram fora desta versão por dependerem de contas e serviços de cada pessoa. Se quiser, dá para montar depois:
- `warp-sessao mensagem <tarefa> <etapa> --texto "…"`: manda um ajuste para a aba que já está rodando, sem abrir etapa nova (cola pela área de transferência para não perder acentos).
- `warp-sessao reabrir <tarefa> <etapa>`: recria uma aba registrada que não abriu (por exemplo, porque a janela perdeu o foco).
- Contas extras e rodízio (`--conta auto`): várias contas do mesmo programa (`conta-2`, `conta-3`…), cada uma com login próprio. O Codex pega a conta mais livre (o maior uso entre a janela de 5 horas e a semanal); o Claude Code usa a conta da vez. Conta sem login ou no limite é pulada; sem conta livre, o lançador para e diz a primeira hora de volta. Todas usam a cota do próprio plano.
- Vigia de cota: um serviço do computador, sem IA, que confere as sessões a cada poucos minutos. Perto de 85% da cota, pede à sessão para fechar a unidade, salvar o estado e parar. No limite, grava um `PASSAGEM.md` (briefing, estado, git e commits) e avisa {{CHEFE}}, que abre a continuação em outra conta. Até duas passagens por etapa.
- Paralelo: `warp-sessao paralelo` divide uma tarefa grande em partes independentes, cada uma com aba, conta, branch e worktree próprios a partir do mesmo commit; `warp-sessao juntar` espera todos os PRONTO e faz o merge num worktree de integração, conferindo os testes. Só compensa em partes grandes que não mexem nos mesmos arquivos.
