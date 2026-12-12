# Sessões de código no Warp: manual

Manual de quem abre sessões de código no Warp de {{NOME}} (o bot Dev; {{CHEFE}} em caso de necessidade).

## Por que no Warp
O trabalho de código roda no Warp, na pasta do projeto. Ali carregam os MCPs do projeto, os plugins, os hooks e o CLAUDE.md/AGENTS.md. Dentro do MausBot, os bots rodam sem nada disso. O MausBot fica com a conversa, a coordenação e a conferência.

## Janelas e abas

- Uma janela por tarefa, com grupo, cor e uma aba por etapa. Se a janela ainda estiver no título de uma das abas da tarefa, a etapa seguinte abre nela. Se a janela não aparecer pelo título, a etapa abre em uma janela nova com o mesmo grupo.
- A abertura usa as configurações do Warp. O lançador não envia teclas a uma janela.
- Codex usa verde, agy usa azul e Claude Code usa amarelo. `--cor` fixa a cor das abas da tarefa.

## Lançador `warp-sessao`

O comando fica em `~/.local/bin/warp-sessao` no Linux e no Mac. No Windows, use `warp-sessao.cmd`.

- `warp-sessao abrir --grupo "Tema" --pasta DIRETÓRIO [--etapas a,b,c] [--briefing ARQUIVO] [--so-leitura]` abre a tarefa e imprime a pasta em `~/Workspace/runs/<data>-<slug>/`.
- `warp-sessao etapa PASTA-DA-TAREFA NOME [--briefing ARQUIVO] [--so-leitura]` abre uma etapa nova. Modelo, esforço e programa são herdados quando não especificados. `--advisor off` desliga o advisor herdado.
- `warp-sessao liberar PASTA-DA-TAREFA NÚMERO-OU-NOME --briefing ARQUIVO [--so-leitura]` escreve o briefing que a aba estava esperando.
- `warp-sessao tempo --briefing ARQUIVO [--modelo MODELO] [--cli PROGRAMA]` estima a duração pelo histórico local.
- `warp-sessao reabrir PASTA-DA-TAREFA NÚMERO-OU-NOME [--simular]` recupera a aba de uma etapa já registrada.
- `warp-sessao teste` abre abas de demonstração que só exibem texto. Feche as abas manualmente depois.

Em `abrir` e `etapa` você pode informar `--modelo`, `--esforco low|medium|high|xhigh|max`, `--cli claude|codex|agy` e `--advisor opus|fable|sonnet` ou o identificador completo do modelo. O advisor vale só no Claude Code. Use a opção na abertura, pois `/advisor` na sessão muda o padrão global. Em `abrir` também há `--cor`, `--sem-confirmacao`, `--com-confirmacao` e, só para o agy, `--modo plan|auto|accept-edits`.

Apelidos disponíveis: fable, opus, sonnet, haiku (Claude Code), sol, astra (Codex) e neon, hydrogen, carbon, orquestrador (agy). O lançador aceita também o identificador completo. O padrão é Claude Code com Opus.

## Briefing e só leitura

Inclua `## O que já existe` no briefing. Registre onde procurou e o que encontrou. Por exemplo, “Procurei no repositório do projeto e não achei teste para esse fluxo”. Se a seção faltar ou estiver vazia, `abrir`, `etapa` e `liberar` recusam o briefing com código **5**. Quando você abre uma aba sem briefing, ela espera `liberar`.

Para uma auditoria ou outra tarefa que só lê e relata, use `--so-leitura`. O lançador dispensa a seção e instrui o agente a escrever apenas a entrega na pasta da etapa. O modo sem confirmação fica desativado nas abas novas. A opção carrega a instrução de trabalho no briefing e mantém as permissões normais do programa. Se usada em `abrir`, vale para todas as etapas. Em `etapa` ou `liberar`, vale para aquela etapa.

## Tempo e retomada

`tempo` compara briefings pelo tamanho e calcula a mediana das até dez sessões completas mais parecidas. Quando há pelo menos cinco do mesmo modelo, prioriza esse modelo. Com menos de três exemplos, avisa que falta histórico. A estimativa também aparece ao registrar um briefing. A duração medida vai do briefing ao `PRONTO` com `ok`.

`reabrir` usa o mesmo briefing, pasta e modelo, e orienta a ler o arquivo de estado e o resultado parcial quando o programa anterior já começou. `--simular` mostra a aba, pasta e comando previstos. O lançador protege cada etapa contra duas execuções ao mesmo tempo.

| Saída | O que fazer |
|---|---|
| **4** | A sessão ainda está aberta. Volte para a aba em andamento. |
| **6** | Falta liberar o briefing ou a sessão aberta está parada. Libere o briefing ou continue pela aba que já está aberta. |
| **7** | O lançador não conseguiu confirmar que a sessão anterior saiu. Confira a aba no Warp. Etapas antigas sem registro de execução também retornam esse código. |

No Claude Code em Linux e Mac, o lançador consegue distinguir uma sessão aberta e ociosa quando o programa registra esse estado. Nos outros casos, uma sessão ainda aberta retorna **4**. O lançador nunca encerra um processo ao reabrir uma etapa.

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
- `RESULTADO.md`: o que foi feito, onde está (caminhos, branch, commits), o que ficou de fora ou falhou (com a saída real dos testes) e as decisões de {{NOME}}. O lançador acrescenta o contrato ao briefing. No fim, use `## Como conferi do jeito que {{NOME}} usa` para dizer, em até cinco linhas, de onde você conferiu, o que viu e o que faltou. Escreva o caminho ou endereço na última linha, começando por `Onde {{NOME}} vê isso agora:`.
- `PRONTO`: criado por último, com `ok` ou `bloqueado`.

## Como poupar contexto
- Tarefa nova = sessão nova. Etapa nova recebe só o que precisa da anterior (o caminho do RESULTADO.md dela), não a conversa inteira.
- Num chat grande do MausBot, ao mudar de assunto ou passar de uns 150 mil tokens, {{CHEFE}} sugere um chat novo com resumo e espera o aceite.
- Claude Code (opcional): `"autoCompactWindow": 200000` em `~/.claude/settings.json` antecipa a compactação para perto de 167 mil tokens.
- Codex (opcional): `service_tier = "default"` em `~/.codex/config.toml` poupa cota; `approvals_reviewer = "auto_review"` deixa o revisor automático responder aos pedidos de permissão.
- Sessões Claude Code em Opus ou Fable configuram Sonnet como modelo padrão dos ajudantes. Quando houver ajudante, ele devolve até 40 linhas com as fontes. Modelo atribuído explicitamente ao ajudante segue a regra do Claude Code.
- Na sessão manual, quem decide o `/clear` é {{NOME}}.

## Pasta certa por assunto
- Projetos ficam em `{{PROJETOS}}`. Nunca em ~/Workspace solto, nunca em ~ (o lançador recusa a pasta pessoal).
- Assunto novo sem pasta: crie um worktree novo (feat/<slug>) a partir do repo principal. Nunca mexa no main de um repo que tem worktree ativo de outra tarefa.

## Cuidados
- Tarefa do Claude Code aberta num worktree próprio (não o checkout principal, branch que não é main/master) roda sem pedir permissão, com a trava `bin/trava-sem-confirmacao.py` (gancho que bloqueia push, PR/merge no GitHub, deploy, publicar pacote, apagar container ou volume, Supabase em produção e parar serviço). `--com-confirmacao` força pedir permissão. Repo principal, Codex e agy continuam pedindo, a menos que venha `--sem-confirmacao`. Por isso: trabalho de código numa tarefa nova = crie o worktree antes de abrir a sessão. Regras suas a mais: `~/.config/kit-mausbot/trava-extra.txt`.
- Abra tarefas em pastas de projeto que você conhece. O lançador registra a pasta escolhida no Claude Code. No Codex, grava a confiança na raiz do projeto quando a pasta acima já é confiável e o projeto ainda não tem uma decisão própria. Se não houver confiança cadastrada, confirme pelo próprio Codex na primeira abertura.
- Teste de Claude feito de dentro do MausBot herda variáveis que escondem ferramentas: no Linux e no Mac use `env -i`.

## Como funciona em cada sistema

| | Linux | Mac | Windows |
|---|---|---|---|
| Configurações do Warp | `~/.local/share/warp-terminal/` | `~/.warp/` | `%APPDATA%\warp\Warp\data\` |
| Abrir a configuração | `xdg-open` | `open` | `os.startfile` |
| Focar a janela pelo título | `wmctrl` e `xdotool`, quando a janela é visível pelo XWayland | AppleScript e System Events | PowerShell e user32 |
| Comando do agente | Bash com o briefing inteiro | Bash com o briefing inteiro | PowerShell com instrução para ler o arquivo do briefing |

Se o foco não puder ser confirmado, a etapa abre numa janela nova. No Mac, permita Acessibilidade ao aplicativo que lança a sessão para juntar etapas na mesma janela. Os testes unitários cobrem a geração das configurações para Mac e Windows. Abrir de verdade em cada sistema exige o Warp instalado.
