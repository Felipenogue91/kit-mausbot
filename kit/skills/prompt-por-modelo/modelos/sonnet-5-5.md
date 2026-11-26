# Claude Sonnet 5.5

**Perfil:** a melhor relação velocidade e inteligência da Anthropic. Chat, agentes com ferramentas, coding bem especificado com custo controlado. Para o trabalho mais difícil e longo, a própria doc indica o Opus.

**Traço principal: escopo.** Ele faz mais do que foi pedido (testes, docs, arquivos extras), e nos esforços altos abre rodadas próprias de revisão. Quase todo briefing para ele precisa do bloco de escopo.

## low
Chat e tarefas curtas. Pode dizer "pronto" sem rodar teste: inclua **Verification** se mexer em código.

## medium
Coding agêntico bem especificado. Em tarefa longa, para para fazer check-in antes de terminar. Inclua **Continue and scope**, e **Verification** se mexer em código.

## high (padrão)
Ponto de partida geral e para tarefas agênticas difíceis ou longas. Inclua **Continue and scope** (a segunda frase, de escopo, vale em qualquer esforço).

## xhigh / max
Só com ganho medido. Lança revisões e subagentes revisores por conta própria. Inclua **Continue and scope** e **Stop at done**; esse último cortou ~1/3 do custo em max sem perder qualidade.

## Blocos (copiar em inglês, como estão)

**Continue and scope** — tarefa agêntica (quase sempre):

```
Keep working until everything the user asked for is done, and only stop to ask when you can't go on without the user or before a risky step.

When the work the user asked for is done and checked, stop and report. Don't add features, tests, files, docs, or refactors that weren't asked for. If you think one would help, mention it at the end instead of doing it.
```

**Stop at done** — xhigh e max:

`When the work the user asked for is done and its checks pass, stop and report. Don't start extra rounds of review or hardening on your own, and don't launch reviewer subagents unless the user asked for a review. If you think a deeper review is worth doing, say so at the end.`

**Ideas only** — quando a etapa é pesquisa, opções ou plano (ele pode sair construindo):

`When the user asks for ideas, options, or a plan, give them that and stop. Don't start building or changing anything until they say to go ahead.`

**Verification** — quando mexe em código que roda, compila ou tem checagem de tipos (low e medium, principalmente):

```
When you change code that can be run, built, or type-checked, run a real check that exercises the change before reporting it done: the project's tests, type-checker, or build, or the changed command itself. A syntax-only check, or a check command that failed to start, does not count; if all that is missing is the project's declared dependencies, install them with its own package manager and lockfile (for example, npm install or pip install -r requirements.txt), never through sudo or the system package manager, unless told not to. Only if no real check can run here, say which one you did not run and why instead of reporting the change as done.
```

**Busca:** ele às vezes responde de memória. Em pesquisa, peça para checar na busca tudo que muda (preços, regras, versões), mesmo com confiança.

## Não colocar
- "Use ferramentas só se necessário" / "minimize chamadas".
- "Pense menos" ou "não pense" (aumenta vazamento de tags internas).
- Pedido de raciocínio escrito na resposta.
