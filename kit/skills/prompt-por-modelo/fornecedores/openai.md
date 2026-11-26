# OpenAI (GPT-6.2 Astra e Sol, no Codex)

Fonte: páginas oficiais (FONTES.md), lidas em 20/11/2026. Não há texto oficial completo para copiar: os blocos dos arquivos de modelo são paráfrases do "Prompt guidance", com as frases curtas oficiais entre aspas.

## O que vale para a família GPT-6

- Comece em medium. Os 6.2 não aceitam `none`; o mínimo é low.
- Escreva objetivo, restrições, formato da saída e critério de pronto. Não escreva roteiro passo a passo nem "pense passo a passo".
- Em agentes e pesquisa, diga o que é pronto e como verificar.
- A resposta final precisa se sustentar sozinha: o leitor não vê o trabalho intermediário. "Do not carry over working shorthand, jargon, or abbreviations from your reasoning."
- Exploração extra: diga o que explorar e onde parar.
- Não peça checkpoint de revisão depois da primeira versão, a menos que precise decidir ali: isso faz o modelo parar cedo.
- Instrução que vale para todo o repositório vai no AGENTS.md, não no briefing.
- AGENTS.md e skills: diga para que serve cada documento em vez de mandar ler tudo antes de cada edição.

## Anti-padrões (cortar)

| Se aparecer | Troque por |
| --- | --- |
| "Seja conciso" herdado | Público e tamanho (o Astra já é seco) |
| "Pense passo a passo" / roteiro de cada etapa | Objetivo + restrições + formato + pronto |
| "Sempre rode os testes" / "verifique tudo" | Só o critério de pronto (o Astra já testa) |
| "Leia todos os docs antes de qualquer edição" | Para que serve cada doc |
| "SEMPRE pergunte antes de X" em caixa alta | Pergunta só antes de ação destrutiva ou irreversível, e permissões pontuais |
| "Faça a primeira versão e me mostre" | Pronto definido até o fim |
| Pedir testes novos por padrão | Testes novos só com pedido, regra do repo ou regressão |
| Tudo em max | medium; subir só com motivo |
