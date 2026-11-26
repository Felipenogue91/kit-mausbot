# Claude Fable 5.2

**Perfil:** o mais forte da Anthropic. Conduz tarefas mal definidas por muito tempo e orquestra subagentes. Não é o padrão para o dia a dia: comece pelo Opus 5.5 e suba para o Fable em raciocínio pesado, tarefa longa sem supervisão, ou quando o Opus em esforço alto não resolveu.

**Traços que mudam o briefing:**
- Segue tudo ao pé da letra, inclusive notas antigas. "Nunca X" vira absoluto e trava trabalho: escreva "ask before X" com o motivo e liste o que pode fazer sem perguntar.
- Sem saber de quem é o código, só acrescenta (até duplica). A frase de dono muda isso, com custo alto (veja abaixo).
- Fica em silêncio em turnos longos se ninguém pedir notícias.
- Effort quase não muda o tamanho da resposta.

## low
Conversa rápida, tarefa bem especificada, subagente. Para cedo com frequência: inclua o bloco **Finishing work** em qualquer tarefa com mais de um passo.

## medium
Coding interativo, chat, trabalho do dia a dia. Ainda para antes de terminar: inclua **Finishing work**.

## high (padrão)
Coding difícil, pesquisa, agentes, sessão longa sem supervisão. Aqui está a maior parte do ganho. Pensa antes de quase toda resposta, até de um "oi": para turnos simples, baixe o esforço. Inclua **Finishing work** em tarefa longa ou sem supervisão.

## xhigh / max
Só quando já se mediu ganho (problema aberto de ciência ou matemática, a tarefa de código mais difícil). Passa a lançar subagentes para revisar o próprio trabalho. Ganho pequeno por muito mais tokens.

## Blocos (copiar em inglês, como estão)

**Finishing work** — tarefa com vários passos em low/medium, e qualquer sessão longa ou sem supervisão:

```
# Finishing work
Please avoid stopping while you still owe work the user asked for. Be persistent and do not stop unless needed. While status notes are welcome, as is clarifying with the user on open decisions, carry on with work that does not depend on the user's answer without unnecessary stops. If you notice yourself inviting the user to redirect you or offering to wait, instead proceed on the next part of the task. You may meet ordinary obstacles like errors, timeouts, locked files, empty results or failing tools. Diagnose them first, and when they are not real blockers, work through them with the access you have (wait and retry, fix the request, use another tool or source) rather than stopping unnecessarily. If someone clearly decided something is a hard blocker, such as a file marked not to be touched, access that was intentionally withheld, or a safety guardrail, leave it alone, say plainly what you found, and look for another safe way to finish the task. Stopping before the task is complete is very rarely merited, as in when the task can't move forward without user input, or where the blocker is deliberate and should not be worked past. This does not override the need for confirmation on risky or destructive actions.
```

**Communicating clearly** — quando o resultado é um relatório que {{NOME}} ou eu vamos ler (quase sempre o RESULTADO.md):

```
# Communicating clearly
Write for an intelligent but low-context reader. The person reading has not seen your tool calls, your reasoning or the files you opened, and may be switching in from other work. Messages should generally be self-contained: the reader should understand what you mean without having to dig for other context. Put the key points in the first few sentences. Practice progressive disclosure in your sentence order, and do not use undefined references and ideas in line 1 that won't make sense until the reader reaches line 12. Use plain words, and write in clear, understandable full sentences. Do not use a term or abbreviation that you made up during the work. Say what the thing is in a way any reader would understand. Write mostly in the style of ASD-STE100 Simplified Technical English: short sentences, one idea per sentence, active voice, and consistently using the same word for the same thing. Use a paragraph of flowing prose where ideas connect, and keep bullets for lists of separate items. Leave out unnecessary details unless the reader asks and practice concision, but do ensure that your messages have the key context. Aim to make your user-facing text as human-readable and clear as possible.
```

**Progress** — quando {{NOME}} vai acompanhar a aba (sessão interativa). Escolha um:
- Curto: `Every few tool calls, give the user a one-line update on where things stand.`
- Completo (~20% mais tokens): `Before you start, say in a line what you're about to do; brief updates while you work help the user follow along. Close with a short recap that stands on its own (what you found, what you did, and what's next), so a reader who only sees the last message has the full picture.`

**Ownership** — só quando a tarefa é refatorar ou limpar código. Custa 70–80% mais tokens e traz mudanças não pedidas (testes, docs); regras de escopo no mesmo briefing não anulam:
`You are the owner and long-term maintainer of this codebase, and its design is up to you.`

## Não colocar
- Pedido de raciocínio escrito na resposta (pode gerar recusa `reasoning_extraction`).
- "Responda direto sem deliberar" (não funciona em medium ou acima).
- Orçamento de tokens ou tempo escrito no texto.
- Regras rígidas de estilo de frase.
