# GPT-6.2 Astra (Codex: `--modelo astra`)

**Perfil:** o mais capaz da OpenAI, para os projetos mais difíceis do começo ao fim. Custa 4x o Sol. Use quando o Sol não resolveu, mesmo em esforço alto.

**Traços que mudam o briefing:**
- Conciso demais por padrão. Não escreva "seja conciso"; diga o público e o nível de detalhe.
- Hesita sobre até onde ir: com objetivo vago, propõe o próximo passo e espera. Defina pronto até o fim e autorize suposições reversíveis.
- Leva a sério demais regras fortes de "pergunte antes" e para.
- Já roda testes sozinho: "sempre rode os testes" vira teste à toa.
- Jargão do trabalho intermediário vaza na resposta final.

## low
Tarefa rotineira e bem definida (reescrita, extração, roteamento). Briefing curto: objetivo, formato, pronto.

## medium (padrão)
Ponto de partida oficial. Inclua **Task completion** em qualquer tarefa com vários passos.

## high
Raciocínio difícil, debug complexo, agente de alto valor. Esforço alto também ajuda a persistir até as checagens finais. Inclua **Task completion**.

## xhigh
Pesquisa profunda ou agente muito longo, com motivo claro.

## max
Quase nunca: em benchmark independente empata com xhigh, gastando bem mais.

## Blocos (paráfrase do guia oficial; não há texto completo para copiar)

**Task completion** — tarefa com vários passos:

```
Keep working within scope until the result is delivered. "Avoid stopping to end the turn while the task is incomplete or if there is an authorized next step you can take." Don't end the turn with a plan or with routine decisions for the user. When something is ambiguous, "make reasonable, reversible assumptions to carry work forward", and list the assumptions and decisions at the end.
Stop only if the scope changes in a significant way, there is a real blocker, a decision only the user can make, or the next action is irreversible or destructive.
"Before ending a turn or calling your work complete, check that your work fully satisfies what the user asked for."
```

**Autonomy** — diga o que ele pode fazer sem perguntar: ações seguras e reversíveis (criar worktree, branch, commit local, rodar a suíte de testes local). Pergunta só para destrutivo ou irreversível.

**Final answer** — sempre que o resultado é um relatório:

`Write the final answer from scratch for a reader who has not seen the work. Lead with the key points, keep the technical detail, use active voice and the user's own terms. "Do not carry over working shorthand, jargon, or abbreviations from your reasoning."`

**Coding style** — tarefa de código:

`Reuse existing logic and follow the project's conventions. Preserve behavior other code depends on. Keep the code readable, without needless indirection or code-golf expressions. "Skip new tests unless requested, required by the repo, or needed to catch a specific regression."`

**Texto de outra pessoa:** peça para preservar o conteúdo e as palavras do autor e fazer só as edições pedidas.

## Não colocar
- "Seja conciso", "sempre rode os testes", "verifique tudo".
- "SEMPRE pergunte antes de…" genérico.
- "Faça uma primeira versão e me mostre" (a menos que precise mesmo decidir ali).
