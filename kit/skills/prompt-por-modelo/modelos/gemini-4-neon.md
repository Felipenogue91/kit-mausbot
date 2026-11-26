# Gemini 4 Neon (agy: `--modelo neon`)

**Perfil:** qualidade de fronteira com conclusão rápida, em engenharia, trabalho de conhecimento e ciência. Padrão de conversa nova no agy. Em sessões longas relê menos arquivos, lida bem com compactação, inventa menos e tem menos excesso de iniciativa. No agy o contexto é 512K.

Leia antes `fornecedores/google-agy.md`: no agy, modo e comandos substituem boa parte do texto.

## low
Chat rápido, tarefa curta, custo sensível. Briefing curto e direto.

## medium
Coding interativo, protótipo de interface, chamadas de ferramenta rápidas.

## high (padrão)
Coding complexo, agentes, ferramentas, trabalho com imagem ou documento. Comece aqui.

## xhigh (Extra)
Só quando high falhou num problema difícil de várias etapas. Mais lento e caro; o Google avisa que pode pensar demais em prompt simples.

## Como montar o briefing
- Primeira linha `/goal <objetivo verificável>` quando a sessão deve ir até o fim sozinha; `--modo plan` quando a arquitetura é desconhecida.
- Depois: contexto (onde está o material e por quê), restrições, formato da saída. Um só estilo de delimitador.
- O Gemini é conciso: se quer um relatório detalhado no RESULTADO.md, diga o nível de detalhe.
- Regras de aprovação ficam no `--modo`, não no texto.
