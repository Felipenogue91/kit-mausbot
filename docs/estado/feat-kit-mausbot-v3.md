# Estado (atualizado em 2026-12-11 21:05 por Codex)

## Fazendo agora

Integrando o Kit MausBot v3 só neste worktree. Ordem E, B, C, F, D e A, todas a partir de `c1389178ae6057a8b61fe2e69697cde0e2057b1f`.

## Próximo passo exato

O RESULTADO da parte A já foi lido. Rodar `git merge --no-ff feat/kit-mausbot-v3-a`, conferir conflitos, testar, registrar e gravar RESULTADO.md e PRONTO nesta ordem em `8-juntar/`.

## Decisões em aberto

Nenhuma até aqui.

## Feito e verificado

- E, 1 commit, merge limpo `725552d`. Suíte `python3 -m pytest -q tests kit`: 130 passaram e 3 subtestes passaram em 98 s. Sintaxe Bash e checagem do diff passaram. `bash verificar-dados.sh` saiu com código 1 e seis ocorrências de nome padrão no perfil e no histórico. A etapa F traz a exceção.
- B, 1 commit, merge limpo `720098c`. Suíte: 1 falha em `TestTextos.test_campos_conhecidos`, 135 passaram e 5 subtestes passaram. O teste geral rejeita campos novos de rotinas; os 6 testes dos geradores passaram. Sintaxe Bash e diff passaram. Varredura refeita após corrigir o registro da integração: código 1 com oito ocorrências do nome padrão.
- C, 2 commits, merge `a3fa943` com união mecânica dos campos de `tests/test_kit.py`. Suíte: 3 falhas, 133 passaram e 5 subtestes passaram. Além dos campos de rotinas, os testes do instalador de Linux e Windows encontraram `{{NOME}}` no `conhecer.md` copiado. Reinstalação simulada substituiu uma resposta por uma cópia do modelo. Instruções do chefe com 8023 bytes; 4 arquivos de rotinas gerados. Sintaxe e diff passaram; varredura com os oito achados do nome padrão.
- F, 2 commits, merge `f0724da` com união mecânica dos campos de `tests/test_kit.py`. Suíte: as mesmas 3 falhas, 133 passaram e 5 subtestes passaram. Sintaxe Bash, diff e varredura de dados passaram. Sete cabeçalhos YAML válidos; avatar PNG 1254 × 1254 de 1894525 bytes. Geração local: 10 bots em 3 times, modo-zoeira ligado no YAML e 4 arquivos de instruções de rotinas pausadas. O template gerou 10 bots e pediu envio manual da foto.
- D, 1 commit, merge limpo `639e132`. Suíte: as mesmas 3 falhas, 149 passaram e 36 subtestes passaram. Rodada isolada do Warp: 30 testes e 31 subtestes passaram. CLI mostrou `reabrir` e `tempo` na ajuda. Sintaxe Bash, diff e varredura passaram.
