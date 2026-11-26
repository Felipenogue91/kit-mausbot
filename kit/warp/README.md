# Sessões de código no Warp: manual

Manual de quem abre sessões de código no Warp de {{NOME}} (o bot Dev; {{CHEFE}} em caso de necessidade).

## Por que no Warp
O trabalho de código roda no Warp, na pasta do projeto. Ali carregam os MCPs do projeto, os plugins, os hooks e o CLAUDE.md/AGENTS.md. Dentro do MausBot, os bots rodam sem nada disso. O MausBot fica com a conversa, a coordenação e a conferência.

## Janelas e abas
- Linux: duas janelas do Warp, a de {{NOME}} (manual) e UMA do MausBot, com abas azuis. Tarefa nova vira grupo de abas novo nessa janela.
- Mac e Windows: uma janela por tarefa, já com o grupo, a cor e as abas (sem digitar nada). Etapa nova entra na janela da tarefa; se ela foi fechada, a etapa abre numa janela nova com o mesmo grupo.
- Tarefa em etapas (pesquisa, análise, plano…): um grupo com uma aba por etapa.

## Lançador `warp-sessao` (`~/.local/bin/warp-sessao`, no Windows `warp-sessao.cmd`)
- `warp-sessao abrir --grupo "Tema" --pasta <projeto> [--etapas a,b,c] [--briefing <etapa1.md>] --modelo <apelido ou id> [--esforco low|medium|high|xhigh|max] [--advisor opus|fable|sonnet] [--cli claude|codex|agy] [--modo plan|auto|accept-edits] [--sem-confirmacao | --com-confirmacao] [--cor blue]`. Imprime a pasta da tarefa em ~/Workspace/runs/<data>-<slug>/ (subpastas <n>-<etapa>/).
- `warp-sessao etapa <pasta-da-tarefa> <nome> [--briefing] [--modelo] [--esforco] [--cli] [--advisor A|off]`: aba nova no fim do grupo. O que não vier herda da tarefa.
- `warp-sessao liberar <pasta-da-tarefa> <n ou nome> --briefing <arq.md>`: escreve o BRIEFING.md e a aba que esperava começa.
- `warp-sessao teste`: tarefas de mentira, não gasta sessão (feche as abas depois).
- Apelidos: fable, opus, sonnet, haiku (claude); sol, astra (codex); neon, hydrogen, carbon, orquestrador (agy). Também aceita o id completo. Sem --modelo e sem --cli = claude-opus-5-5. --modo só no agy. O advisor só vale no Claude Code; use sempre o flag, nunca o `/advisor` dentro da sessão (ele grava como padrão global).
- O lançador acrescenta sozinho o contrato de entrega (RESULTADO.md e PRONTO). Não repita isso no briefing.

## Escolha do modelo (obrigatória)
- Toda sessão nova passa antes pela janela de escolha (programa, modelo, esforço e, no Claude Code, advisor), mesmo quando a ideia de abrir a sessão foi sua. Só pula quando {{NOME}} já disse o modelo no pedido.
- A janela é a página `~/.agents/warp/escolher-modelo.html`, mostrada no chat como página. Troque só o objeto REC do topo (recomendação e motivo). A caixa de botões comum não serve: não filtra a segunda lista pela primeira e não volta depois de respondida.
- A recomendação padrão é o Opus, que roda na cota do plano. O Fable gasta créditos extras e só entra quando o ganho justifica.
- O briefing segue a skill `~/.agents/skills/prompt-por-modelo` (SKILL.md, depois só fornecedores/<f>.md e modelos/<m>.md na seção do esforço). O advisor segue a `~/.agents/skills/advisor-por-tarefa`.

## Fluxo
1. Abrir com a etapa 1.
2. Esperar o PRONTO da etapa, com prazo.
3. Ler só o RESULTADO.md e conferir contra o que foi pedido.
4. Escrever o briefing da próxima etapa e liberar.
Sem PRONTO até o prazo: avise {{NOME}} (Warp fechado ou computador suspenso).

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
