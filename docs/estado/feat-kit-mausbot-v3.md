# Estado (atualizado em 2026-12-11 20:57 por Codex)

## Fazendo agora

Integrando o Kit MausBot v3 só neste worktree. Ordem E, B, C, F, D e A, todas a partir de `c1389178ae6057a8b61fe2e69697cde0e2057b1f`.

## Próximo passo exato

O RESULTADO da parte B já foi lido. Rodar `git merge --no-ff feat/kit-mausbot-v3-b`, conferir a suíte e atualizar este arquivo. Depois faltam C, F, D, A e a entrega em `8-juntar/`.

## Decisões em aberto

Nenhuma até aqui.

## Feito e verificado

- E, 1 commit, merge limpo `725552d`. Suíte `python3 -m pytest -q tests kit`: 130 passaram e 3 subtestes passaram em 98 s. Sintaxe Bash e checagem do diff passaram. `bash verificar-dados.sh` saiu com código 1 e seis ocorrências de nome padrão no perfil e no histórico. A etapa F traz a exceção.
