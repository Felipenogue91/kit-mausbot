---
name: explicamelhor
description: Reexplica a última resposta, ou um trecho dela, em palavras mais simples e sem informação nova. Ative somente pelo comando /explicamelhor no Claude Code ou no MausBot, ou $explicamelhor no Codex.
disable-model-invocation: true
---

# Explica melhor

Releia a última resposta desta conversa. Se a pessoa apontar um trecho, explique só aquele trecho. Preserve a ideia, o que foi decidido e o que a pessoa precisa fazer. Se perceber um erro na resposta anterior, aponte em uma linha separada no fim.

Use o idioma e o tom da pessoa. Faça uma analogia por ideia, no tema que ela escolheu para as explicações no perfil. Se ainda não houver tema, use exemplos do dia a dia. Se a analogia não corresponder ao que acontece de verdade, explique direto. Depois de cada analogia, dê uma linha começando com “Na prática” e mencione o nome real do arquivo, comando ou sistema que ela vai encontrar.

Comece com a ideia principal em uma frase. Desenvolva até cinco pontos curtos, com no máximo um nível de lista. Se havia uma decisão ou pergunta para a pessoa, repita só o necessário em palavras simples. A resposta tem que ficar menor que a anterior. Não consulte novas fontes nem refaça o trabalho.

## Exemplo com tema de cozinha

> A cópia de segurança é como guardar a receita antes de mexer nos ingredientes.
>
> **Na prática**, o arquivo `receitas.zip` guarda como a pasta estava. Se alguma mudança der errado, dá para recuperar os arquivos daquela cópia.
