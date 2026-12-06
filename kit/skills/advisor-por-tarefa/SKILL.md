---
name: advisor-por-tarefa
description: Decidir se uma sessão do Claude Code (aba do Warp pelo warp-sessao) liga o advisor (/advisor, --advisor) e com qual modelo, e o que entra no briefing quando liga. Use junto com a prompt-por-modelo, sempre que o programa escolhido for o Claude Code, e quando {{NOME}} perguntar se vale ligar o advisor numa tarefa.
---

# Advisor por tarefa

O advisor é um segundo modelo, mais forte ou do mesmo nível, que o modelo principal consulta no meio da tarefa. Ele lê a conversa inteira e devolve um plano, uma correção ou um "pare". Ele não usa ferramentas, não lê arquivos e não verifica nada sozinho. Quem decide quando chamar é o modelo principal. A instrução só aumenta ou diminui a chance de ele chamar.

Base: a página oficial da API (lida em 25/11/2026), de onde vêm os blocos em inglês.

## Passo a passo

1. **Só vale para o Claude Code.** Codex e agy não têm advisor. Bot do MausBot e rotina de fundo também ficam sem, porque o advisor não é configurado lá.
2. **Decida pela tabela abaixo**, com o modelo principal que a prompt-por-modelo recomendou.
3. **Diga a recomendação na mesma linha do modelo** (ex.: "Sonnet 5.5 · alto + advisor Opus: refatoração longa e bem descrita, o Opus entra só no plano e no fim, gasta menos cota que Opus o tempo todo"). Na janela de escolha, o passo 4 mostra só os advisors que o principal aceita.
4. **Se ligar, ponha no briefing o bloco do principal** (seção "Bloco do briefing").
5. **Abra com `--advisor`** no warp-sessao. Use o flag e não o `/advisor` dentro da sessão: o `/advisor` grava o advisor como padrão global e passa a valer em todas as sessões. Se isso já aconteceu, apague a chave do advisor em `~/.claude/settings.json` para voltar a escolher por sessão.
6. **No fim, confira se ele foi chamado** (seção "Conferir").

## Tabela de decisão

Vá de cima para baixo. A primeira linha que bater decide.

| Situação | Decisão |
| --- | --- |
| Tarefa curta ou linear: uma pergunta, um ajuste, poucas etapas, ou cada passo segue direto do resultado anterior | Sem advisor |
| Todo passo exige raciocínio pesado (arquitetura nova, depuração difícil do começo ao fim) | Sem advisor. Suba o modelo principal |
| Execução longa e bem descrita, com a maioria dos passos mecânica, mas em que o plano decide o resultado (refatoração grande, migração, feature em vários arquivos, mapear e editar muitos arquivos) | **Sonnet 5.5 + advisor Opus**. É o par padrão oficial e gasta menos cota que o Opus o tempo todo |
| Execução longa e repetitiva, de baixo risco (renomear em massa, aplicar o mesmo padrão em muitos arquivos, varredura de pesquisa) | Haiku 5.5 + advisor Opus, com um teste pequeno antes de confiar: o guia oficial só lista o Haiku 4.5 |
| Tarefa longa de alto risco (banco de produção, autenticação, pagamento, segurança, sessão sem supervisão com `--sem-confirmacao`) | O Opus costuma trabalhar sozinho. Se uma segunda opinião valer o custo, Opus + advisor Opus. Diga a {{NOME}} que cada chamada relê a conversa inteira na cota |
| O principal já é o Opus, fora do caso acima | Sem advisor |
| A mesma abordagem travou de novo (erro que se repete, abordagem que não converge) | Na próxima etapa, ligue o advisor no mesmo modelo ou acima: ele vê todas as tentativas. Se a parte difícil for previsível, dê a ela uma etapa própria com um modelo mais forte |
| Advisor Fable | Só se {{NOME}} pedir. Roda na mesma cota do plano e na mesma janela de 5 horas, sem crédito extra, mas cada chamada gasta uma fatia maior dela |
| Principal Fable | Sem advisor. Só o Fable aconselha o Fable, e ele costuma trabalhar sozinho |

Alternativa a considerar antes do advisor: **etapas com modelos diferentes** (`warp-sessao etapa ... --modelo`). Se a parte difícil é um bloco claro, como pesquisa e plano no começo, uma etapa em Opus e outra em Sonnet resolve sem o custo de reler a conversa a cada chamada. O advisor é melhor quando não dá para prever em que ponto da tarefa vai aparecer a decisão difícil.

## Pares aceitos (testado em 25/11/2026, Claude Code v2.1.332)

O advisor precisa ser do mesmo nível ou acima do principal. Par inválido não trava: o Claude Code avisa "cannot advise" e segue **sem advisor**. Se a API recusar um par, ele também segue sem advisor, sem erro visível.

| Principal | Advisor aceito | Conferido |
| --- | --- | --- |
| Sonnet 5.5 | Opus (recomendado), Fable, Sonnet | Sonnet + Opus rodou |
| Haiku 5.5 | Opus, Fable, Sonnet | Haiku + Opus rodou sem aviso |
| Opus 5.5 | Opus, Fable | Opus + Sonnet foi recusado ("cannot advise") |
| Fable 5.2 | Só Fable | Não testado (gasta uma fatia maior da cota) |

Haiku nunca é advisor.

## Custo no plano

- Cada chamada relê a conversa inteira, sem cache, e conta na cota do plano. Em sessão longa, cada chamada sai cara. O que economiza é o principal mais barato nos passos mecânicos.
- Todos os modelos do Claude Code, Fable inclusive, usam a mesma cota do plano e a mesma janela de 5 horas, sem crédito extra. O que muda é o tamanho da fatia: Fable gasta mais que Opus, que gasta mais que Sonnet.
- Uma resposta típica do advisor tem de 400 a 700 tokens de texto, ou de 1.400 a 1.800 tokens com raciocínio.
- Advisor ligado não quer dizer advisor usado: o principal pode nunca chamar.
- Ligar o advisor não invalida o cache do principal. Trocar de modelo com `/model` invalida.
- Fica desligado se `DISABLE_TELEMETRY` ou `CLAUDE_CODE_DISABLE_ADVISOR_TOOL` estiverem definidos.

## Bloco do briefing

Junte o bloco às regras do arquivo do modelo na prompt-por-modelo. Os blocos em inglês são o texto testado pela Anthropic: use como estão.

**Principal Sonnet ou Haiku em tarefa de código** (sem instrução, esses modelos chamam pouco em código). Cole os dois blocos:

```text
You have access to an `advisor` tool backed by a stronger reviewer model. It takes NO parameters — when you call advisor(), your entire conversation history is automatically forwarded. They see the task, every tool call you've made, every result you've seen.

Call advisor BEFORE substantive work — before writing, before committing to an interpretation, before building on an assumption. If the task requires orientation first (finding files, fetching a source, seeing what's there), do that, then call advisor. Orientation is not substantive work. Writing, editing, and declaring an answer are.

Also call advisor:
- When you believe the task is complete. BEFORE this call, make your deliverable durable: write the file, save the result, commit the change. The advisor call takes time; if the session ends during it, a durable result persists and an unwritten one doesn't.
- When stuck — errors recurring, approach not converging, results that don't fit.
- When considering a change of approach.

On tasks longer than a few steps, call advisor at least once before committing to an approach and once before declaring done. On short reactive tasks where the next action is dictated by tool output you just read, you don't need to keep calling — the advisor adds most of its value on the first call, before the approach crystallizes.
```

```text
Give the advice serious weight. If you follow a step and it fails empirically, or you have primary-source evidence that contradicts a specific claim (the file says X, the paper states Y), adapt. A passing self-test is not evidence the advice is wrong — it's evidence your test doesn't check what the advice is checking.

If you've already retrieved data pointing one way and the advisor points another: don't silently switch. Surface the conflict in one more advisor call — "I found X, you suggest Y, which constraint breaks the tie?" The advisor saw your evidence but may have underweighted it; a reconcile call is cheaper than committing to the wrong branch.
```

**Haiku em trabalho quase todo de escrita de código:** acrescente o bloco do checkpoint (abaixo). Ganhou cerca de 7 pontos em código e perdeu cerca de 4 em tarefas de leitura e compreensão, por isso não entra em tarefa de pesquisa.

**Principal Opus:** não acrescente bloco. O Opus chama na frequência certa sozinho. Só se uma sessão anterior mostrou que ele quase não chamou, acrescente o checkpoint:

```text
Call advisor for design, architecture, and risk questions where you won't touch a file. If your response would be analysis or a recommendation with no other tool calls, call advisor first. That judgment call is exactly where a second opinion is highest-value. (This does not apply to simple factual lookups or arithmetic; those you answer directly.)

Hard rule: your first write_file, edit_file, or state-changing bash call on a task must be preceded by an advisor call in the same or an earlier turn. Read-only orientation commands (ls, cat, grep, find) are not state-changing. This is a checkpoint, not a difficulty judgment. It applies to one-line edits too.
```

O contrato do warp-sessao já manda salvar o RESULTADO.md antes de terminar. Isso combina com o "make your deliverable durable" do bloco. Não repita.

## Como abrir

`warp-sessao abrir --grupo "Tema" --pasta <projeto> --modelo sonnet --esforco high --advisor opus`

- `--advisor opus|fable|sonnet` ou o id completo. Só com o Claude Code: com codex ou agy, o warp-sessao recusa.
- `warp-sessao etapa <tarefa> <nome> --advisor opus` liga o advisor só naquela etapa. `--advisor off` tira, numa etapa nova, o advisor que ela herdaria da tarefa.
- O warp-sessao checa o par antes de abrir e recusa par inválido, em vez de deixar a sessão rodar sem advisor sem avisar.

## Conferir

- No Warp, cada chamada aparece como uma linha `Advising` com o nome do modelo. `Ctrl+O` mostra a orientação.
- Depois, sem abrir a aba: procure chamadas ao advisor no arquivo da sessão em `~/.claude/projects/<pasta-da-sessão>/*.jsonl` (`grep -c '"name":"advisor"'`). O formato exato foi tirado da documentação e ainda não foi conferido numa sessão real. Na primeira sessão com advisor, confirme e corrija esta linha.
- Tarefa longa com zero chamadas: o advisor não foi anexado ou o principal não chamou. Na próxima sessão com o mesmo modelo, use o bloco de checkpoint.
- Anote no RESULTADO.md da sua conferência (não na memória) quantas chamadas houve e se mudaram o rumo. Com 5 a 10 sessões anotadas, revise esta tabela.

## O que o advisor não faz

- Não substitui testes. Ele só vê a conversa e não abre arquivos.
- Não é trava de segurança. O principal continua tomando a maioria das decisões.
- Não ajuda em tarefa curta. Nela, só gasta cota.
