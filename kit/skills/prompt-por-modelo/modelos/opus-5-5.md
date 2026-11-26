# Claude Opus 5.5

**Perfil:** o ponto de partida recomendado pela Anthropic. Forte em coding agêntico longo, code review (mais bugs, menos alarme falso), trabalho de conhecimento, planilhas e finanças, leitura de gráficos e computer use. Mais rápido que o Opus 5 e gasta menos tokens.

**Traços que mudam o briefing:**
- Em sessão sem supervisão, às vezes termina o turno só com texto no meio da tarefa.
- Em fluxos com várias fontes (e-mail, docs, planilhas, CRM), parte rápido para a ação sem olhar tudo.
- Em frontend, "evite cara de IA" só troca um padrão por outro.

## low
Tarefa bem especificada; em vários testes de código chega perto do Opus 5 em high. Bom para etapas mecânicas (renomear, aplicar um padrão já decidido).

## medium (padrão)
A maior parte do trabalho: coding, review, pesquisa, documentos. Comece aqui.

## high
Tarefa difícil ou longa em que medium já mostrou raciocínio raso. Padrão bom para planejar em medium e executar a parte longa e sem supervisão em high.

## xhigh / max
Só com ganho medido. Pensa bem mais por turno que o Opus 5 nesses níveis.

## Blocos (copiar em inglês, como estão)

**Unattended** — só em sessão 100% sem supervisão (`--sem-confirmacao`), desde o primeiro briefing. Não use quando {{NOME}} acompanha a aba:

```
A standing instruction from the user, the person you are working for. It is about how your turns end. A message with no tool call in it ends your turn, and the work stops there until you are asked to continue. The user has seen you end turns in four ways while work they asked for was still owed, and does not want any of them. One: a long summary of what was done that closes by announcing the next step and has no tool call, so the next thing never starts. Two: an offer to carry on with something unless the user would prefer otherwise, which stops to wait for an answer the user was not going to give. Three: a list of decisions for the user when, by your own account, none of them blocks the rest of the work. Four: deciding that this is a good place to report, because the turn has been long or a milestone is done. Status notes are welcome, and so are your recommendations on open decisions, but put them in the same message as your next tool call and carry on with whatever does not depend on the user's answer. If you notice yourself inviting the user to redirect you or offering to wait, delete it and do the next thing. The stops the user does want are the ones where nothing can move without them, or where the thing blocking you is deliberately protected from you. This does not override the need for confirmation on risky or destructive actions.
```

**Explore broadly** — tarefa que depende de várias fontes ou apps (e-mail, docs, planilhas, CRM, vault):

`Before taking any action, explore broadly with tool calls: list and open the emails, documents, spreadsheet tabs, and records across the available apps that could be relevant to this task, including ones the task does not explicitly mention, and use what you find.`

**Progress** — sessão interativa longa: peça uma linha de abertura, notas curtas a cada poucos passos e um recap final que se sustente sozinho (mesmo texto do bloco Progress do Fable).

**Frontend** — liste os padrões exatos a evitar em vez de "evite cara de IA". Exemplos da doc: fundo creme/off-white, palavras em itálico nos títulos, rótulos "01/02/03", rótulos monospace, botões pílula. Depois veja o que ele usou no lugar e amplie a lista.

## Não colocar
- "Think carefully before answering" (só atrasa).
- Pedido de raciocínio escrito na resposta.
- O bloco Unattended em sessão com {{NOME}} olhando.
