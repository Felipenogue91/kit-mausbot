# Gemini 4 Hydrogen (agy: `--modelo hydrogen`)

**Perfil:** o cavalo de batalha barato da família. Coding do dia a dia (atualizar pacote, boilerplate, teste de função bem definida), agentes com ferramentas, PDFs e tabelas densas, subagentes em paralelo. Inventa bem menos que o 3.8 Flash, agrupa leituras em paralelo e se recupera bem de ferramenta que falha.

Leia antes `fornecedores/google-agy.md`.

## low
Volume, tarefa mecânica, custo sensível.

## medium
Coding interativo e ferramentas sensíveis a latência. Bom padrão para manutenção simples.

## high (padrão)
Coding de várias etapas, agentes, multimodal.

## xhigh (Extra)
Raramente. É a página dele que avisa que xhigh pode pensar demais em prompt simples. Se a tarefa precisa disso, considere o Neon ou o Orchestrator.

## Como montar o briefing
- Tarefa curta e bem definida: objetivo, arquivos, pronto. Sem blocos longos.
- `/goal` só se a tarefa tiver vários passos e um critério verificável.
- Diga o nível de detalhe esperado do RESULTADO.md.
