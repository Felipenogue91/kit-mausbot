# GPT-6.2 Sol (Codex: `--modelo sol`, padrão do config)

**Perfil:** o modelo do dia a dia da OpenAI, de coding a agentes em escala. Um quarto do preço do Astra. Padrão para coding e agentes no Codex.

**Traço principal: vai longe.** A linha Sol trabalha muito tempo sem parar. O risco é passar do escopo, não parar cedo. Mantenha limites de escopo claros e a confirmação antes de ações destrutivas.

**Atenção ao config:** confira no `~/.codex/config.toml` o esforço padrão do Sol. Se estiver em high, sem `--esforco` a sessão sai em high. Passe `--esforco medium` quando a tarefa não pedir mais.

## low
Rotina bem definida, ferramenta, busca simples. Briefing curto.

## medium
Ponto de partida oficial para a maior parte do trabalho.

## high (padrão no config)
Debug difícil, planejamento, comparar opções, agente de alto valor.

## xhigh / max
Só com motivo claro.

## Blocos

**Scope** — quase sempre:

`Do what was asked and stop when it is done and checked. Don't add features, files or refactors that weren't asked for; mention them at the end if they would help.`

**Task completion** — só se ele parar cedo nos testes (normalmente não precisa). Use o bloco do arquivo do Astra.

**Final answer** e **Coding style** — iguais aos do Astra:

`Write the final answer from scratch for a reader who has not seen the work. Lead with the key points, keep the technical detail, use active voice and the user's own terms. "Do not carry over working shorthand, jargon, or abbreviations from your reasoning."`

`Reuse existing logic and follow the project's conventions. Preserve behavior other code depends on. Keep the code readable, without needless indirection or code-golf expressions. "Skip new tests unless requested, required by the repo, or needed to catch a specific regression."`

## Não colocar
- Blocos anti-parada por padrão.
- "Pense passo a passo" ou roteiro de cada etapa.
