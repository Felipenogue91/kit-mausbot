# Anthropic (Fable, Opus, Sonnet, Haiku)

Fonte: páginas oficiais (FONTES.md), lidas em 20/11/2026. Os blocos em inglês são o texto que a Anthropic testou; use-os como estão.

## O que vale para os quatro

- O esforço controla a profundidade. Pedir no texto para pensar menos não funciona bem (no Fable e no Haiku, não funciona).
- Os nomes de esforço não se equivalem entre modelos. Opus 5.5 em medium iguala o Opus 5 em high.
- O esforço quase não muda o tamanho da resposta. Peça tamanho e tom no texto.
- Separe partes longas com tags XML (`<context>`, `<instructions>`, `<input>`). Material longo vem primeiro e a pergunta no fim.
- Exemplos: de 3 a 5, variados, dentro de `<example>`, só quando o formato importa.
- O estilo do prompt contamina a resposta. Briefing cheio de markdown puxa resposta cheia de markdown.
- Peça confirmação só para ações destrutivas, irreversíveis ou visíveis a terceiros, e dê exemplos concretos.
- "Don't speculate about code you haven't opened" reduz invenção em código.
- Em sessões longas: estado em arquivo (JSON para itens, texto livre para notas) e git como registro.

## Anti-padrões (cortar)

| Se aparecer | Troque por |
| --- | --- |
| CAPS, MUST, CRITICAL, "você DEVE" | Frase normal com o motivo |
| "Pense passo a passo e escreva o raciocínio" | Esforço certo. Pode gerar recusa no Fable, Opus e Sonnet |
| "Pense com cuidado antes de responder" | Nada (só atrasa no Opus) |
| "Responda direto, sem deliberar" | Esforço menor |
| "Use ferramentas só se necessário" / "minimize chamadas" | Pedir busca para fatos que mudam |
| "Na dúvida, use a ferramenta X" | "Use X quando ajudar a entender o problema" |
| "Nunca X" sem escopo | "Peça aprovação antes de X, porque…" |
| Orçamento de tokens escrito no prompt | Nada (o Fable gasta conforme o orçamento) |
| Regras rígidas de estilo ("frases de até 20 palavras") | O bloco de comunicação do Fable |
| "Evite cara de IA genérica" | Lista exata dos padrões a evitar |
| "Seja conciso" esperando que esforço baixo resolva | Tamanho pedido no texto |
