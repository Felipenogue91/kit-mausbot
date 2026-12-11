---
name: auditoria
description: Auditoria somente leitura de um repositório, pasta ou sistema, com relatório em arquivo e cada afirmação marcada COMPROVADO ou INFERIDO. Use quando a pessoa digitar "/auditoria" ou pedir "audita X", "faz um inventário de", "mapeia o que existe em", "levanta o estado de", "só leitura, não mexe em nada".
---

# Auditoria somente leitura

Faça um retrato confiável do que existe e sustente cada achado com evidência. A auditoria é somente leitura nos alvos.

## Antes de começar

1. Listar os alvos (repositórios, pastas, sistemas vivos). Se o pedido não deixar claro quais são, perguntar uma vez.
2. Em cada repositório alvo, guardar o retrato inicial: `git status --porcelain` e `git rev-parse HEAD`. Guardar na pasta temporária da sessão, não no repositório.

## Durante

- Não editar, mover, renomear nem apagar nada nos alvos. Não rodar comando que escreve neles (build, formatador, migration, instalação de dependência).
- Em sistemas em uso, faça apenas consultas de leitura pelas interfaces oficiais.
- Fontes: código e configuração, e também `README`, `docs/`, `AGENTS.md`, `CLAUDE.md` e o arquivo de estado da branch. Documentação conta como fonte.
- Se documentação e código discordarem, registrar os dois. O código diz o que roda hoje.
- Auditoria grande: pode dividir a coleta entre agentes em paralelo quando houver autorização para delegar. Cada um devolve fatos com a prova ao lado. Conferir no arquivo os fatos em que a conclusão se apoia.

## Como marcar

- **COMPROVADO**: a prova vem junto, na mesma linha. Caminho absoluto com número de linha, ou o comando e a saída dele.
- **INFERIDO**: conclusão sem prova direta. Dizer de onde ela saiu e o que confirmaria.
- Sem marca, a afirmação não entra no relatório.

## Onde escrever

- Arquivo `auditoria-<tema>-<AAAA-MM-DD>.md`, fora dos alvos: na pasta que a pessoa indicar. Sem indicação, na pasta de trabalho da sessão, desde que ela não seja um dos alvos.
- Provas longas (saídas de comando, listas) vão em arquivo separado, ao lado, com o mesmo nome e o final `-evidencias.md`.
- O relatório abre com o que a pessoa precisa decidir. Depois vêm os achados. Decisão e achado ficam em listas separadas.
- Correção não faz parte da auditoria. Cada correção possível vira uma linha de sugestão no final.

## Antes de entregar

1. Procurar no relatório e nas evidências e-mails, tokens, chaves e senhas, e trocar por `[REMOVIDO]`. Conteúdo de `.env` e de certificado nunca é copiado.
2. Rodar de novo `git status --porcelain` e `git rev-parse HEAD` em cada alvo e comparar com o retrato inicial. Se algo mudou, dizer o que mudou, mesmo que não tenha sido esta sessão.
3. Se o ambiente permitir anexo no chat, anexar uma cópia sem mover o original. Se não permitir, dar o caminho absoluto.

## Resposta no chat

Até 5 itens, em linguagem simples, nesta ordem: o que a pessoa precisa decidir, os achados principais, o resultado da comparação do estado dos alvos, o caminho do relatório.
