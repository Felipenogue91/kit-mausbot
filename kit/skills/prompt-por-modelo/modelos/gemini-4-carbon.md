# Gemini 4 Carbon (agy: `--modelo carbon`)

**Perfil:** o modelo de raciocínio mais forte do Google, feito para fluxos de agente longos. Serve para o que exige profundidade em cada passo: depurar a causa raiz de um bug difícil, desenhar arquitetura, sintetizar material multimodal denso, provas e auditoria de segurança. Gasta mais tokens de raciocínio por turno do que Neon e Hydrogen, então é mais lento e consome mais cota. No plano Pro entra na cota compartilhada do Gemini (confirmado por {{NOME}} em 23/11/2026). Contexto de 1M na API; o agy não diz quanto usa.

Leia antes `fornecedores/google-agy.md`.

**Quando escolher:** só quando o Neon não dá conta, ou quando toda etapa precisa de raciocínio profundo num modelo só. Para o dia a dia, o próprio Google recomenda o Orchestrator.

## low
Raramente vale: para tarefa leve, o Hydrogen ou o Neon fazem mais rápido.

## medium (padrão)
O padrão do Google. A recomendação oficial é ficar em medium, a menos que a tarefa precise de high.

## high
O código ou a tarefa de agente mais difícil. Prompt difícil pode levar vários minutos por turno.

Não tem xhigh.

## Como montar o briefing
- Mesmas regras de texto do fornecedor: preciso, um só delimitador, material longo primeiro e a instrução no fim.
- Dê o problema inteiro com o material de referência (logs, arquivos, o que já foi tentado). É aí que ele rende mais do que o Neon.
- `/goal <critério verificável>` para ir até o fim; `--modo plan` quando a arquitetura ainda não existe.
- Diga o nível de detalhe esperado do RESULTADO.md: o Gemini é conciso por padrão.
