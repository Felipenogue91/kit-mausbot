---
name: voz-da-marca
description: Escrever roteiro, legenda, post, e-mail ou mensagem na voz da marca de {{NOME}}. NÃO ative sozinha. Use só quando {{NOME}} chamar esta skill pelo nome ("/voz-da-marca", "usa a voz da marca") ou quando um bot de conteúdo (Marketing, Studio, Lançador) precisar da voz para uma peça.
---

# Voz da marca (modelo vazio)

Este é um modelo. Ele vem vazio de propósito: a voz é de {{NOME}} e só ele pode descrever. Preencha os arquivos de `references/` com o MausBot (prompt 1, depois peça "me ajuda a preencher a voz da marca") ou à mão. Enquanto um arquivo estiver vazio, a skill pergunta em vez de inventar.

## Como usar

1. Descubra o canal e o formato da peça (Reels, Stories, carrossel, post, e-mail, DM, roteiro longo).
2. Leia `references/identidade.md` (quem fala, para quem, o que nunca dizer) e `references/voz.md` (ritmo, vocabulário, exemplos).
3. Se a peça cita fato, número, preço ou história pessoal, confira em `references/fatos.md`. O que não está lá não entra na peça: pergunte.
4. Mostre primeiro 2 ou 3 caminhos curtos (uma ou duas frases cada) e espere a escolha. Só então escreva a peça inteira.
5. No fim, revise contra a lista "Nunca diga" de `references/identidade.md`.

## Regras

- Nunca invente fato, preço, número, depoimento ou sentimento de {{NOME}}.
- Preço e oferta vêm do arquivo de decisão que {{NOME}} indicar (no vault ou na pasta do Lançador), lido na hora.
- Publicar ou enviar é sempre com o ok de {{NOME}}.
