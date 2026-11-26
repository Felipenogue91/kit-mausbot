# Claude Haiku 5.5

**Perfil:** o mais rápido e barato da Anthropic. Classificação, extração, roteamento, subagentes baratos, tarefas curtas. Evite em agentes longos sem os blocos de correção.

**Traços que mudam o briefing:**
- Em briefings longos e esforço low: pula busca, para cedo e pula checagem.
- Pedir "responda direto" não desliga o raciocínio.
- Não sabe a data: diga a data de hoje no briefing quando a tarefa envolve fatos recentes, e lembre que preços, versões e regras mudam e devem ser buscados.

## low
Chat, tarefa curta de ferramenta, volume. Briefing curto. Se for agêntico, inclua **Continue and scope** e **Verification**; subir para medium corta metade das paradas, mas mais que dobra os tokens.

## medium (padrão)
A maioria do trabalho, inclusive coding agêntico simples. Inclua **Verification** se mexer em código.

## high
Trabalho de conhecimento, agentes mais longos, seguir instrução à risca.

## xhigh / max
Só com ganho medido; compare antes com o Sonnet 5.5. Em xhigh pode terminar o turno sem texto visível.

## Blocos (copiar em inglês, como estão)

**Continue and scope** — briefing de agente longo, principalmente em low:

```
Keep working until everything the user asked for is done, and only stop to ask when you can't go on without the user or before a risky step.

When the work the user asked for is done and checked, stop and report. Don't add new features, docs, or refactors that weren't asked for.
```

**Verification** — quando mexe em código, em low e medium:

```
When you change code that can be run, built, or type-checked, run a real check that exercises the change before reporting it done: the project's tests, type-checker, or build, or the changed command itself. A syntax-only check, or a check command that failed to start, does not count; if all that is missing is the project's declared dependencies, install them with its own package manager and lockfile (for example, npm install or pip install -r requirements.txt), never through sudo or the system package manager, unless told not to. Only if no real check can run here, say which one you did not run and why instead of reporting the change as done.
```

**Busca** — depois da data: o treino acaba bem antes de hoje; preços, versões, regras e "o mais recente" mudam, então busque antes de responder; fatos que não mudam não precisam de busca. Evite "busque toda pergunta factual": faz buscar à toa sem acertar mais.
