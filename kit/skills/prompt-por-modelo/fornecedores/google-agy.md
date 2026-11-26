# Google (agy e Gemini 4)

Fonte: páginas oficiais (FONTES.md), lidas em 20/11/2026. O Google não publicou guia de comportamento por modelo do Gemini 4; as regras de texto vêm da seção do Gemini 3 do guia geral.

## No agy, o texto é só uma das alavancas

Use o recurso nativo em vez de escrever o pedido no briefing:

| Em vez de escrever… | Use |
| --- | --- |
| "Planeje antes de mexer" | `--modo plan` (ou `/plan` no início do briefing) |
| "Não pare até terminar" | `/goal <objetivo>` no início do briefing |
| "Me pergunte antes de começar" | `/grill-me` |
| "Pense muito e verifique várias vezes" | `/boost`, só em bug difícil, race condition ou refatoração muito acoplada |
| "Divida entre agentes" | `/swarm` (arquivos independentes) ou `/teamwork` (vários dias) |
| Regras de aprovação no texto | `--modo` e `/permissions`, que prevalecem |
| Regra repetida em todo briefing | AGENTS.md ou `.agents/rules/` do projeto |

O agy expande comandos com barra no prompt inicial (existe até uma flag para desligar isso no modo `-p`), então um briefing que começa com `/goal` ou `/plan` deve funcionar. Ainda não testei com `-i`: confira na primeira vez.

Modos: `plan` analisa e esboça antes de escrever; `auto` aprova edições e roda comandos na sandbox; `accept-edits` aprova edições e pergunta antes de comandos.

## Como escrever o texto

- Preciso e direto, sem ênfase persuasiva ("é CRÍTICO que…").
- Um só estilo de delimitador: tags XML ou títulos markdown, sem misturar.
- Defina termos ambíguos.
- O Gemini é conciso por padrão: peça detalhe se quiser detalhe.
- Restrições, papel e formato no começo; material longo primeiro e a instrução no fim, com uma frase de ligação.
- Não peça raciocínio passo a passo na resposta.
- Dê o material de referência em vez de contar com o conhecimento geral.
- Exemplos só quando o formato importa, com formatação idêntica entre eles.

## Modelos sem arquivo próprio

- **Gemini 4 Argon:** sai do agy em 30/11/2026, junto com o Gemini 3.8 Flash. Até lá: low, medium e high (sem xhigh). Para tarefa nova, prefira o Carbon (mais profundo) ou o Neon (mais rápido).
- **Orchestrator:** o padrão recomendado pelo agy para o dia a dia. Um modelo grande planeja e revisa (Neon, Carbon ou Argon) e o Hydrogen implementa. `gemini-pro-orchestrator` usa o Carbon; o apelido `orquestrador` do warp-sessao usa o Neon. Esforço fixo: não passe `--esforco`. Briefing com objetivo, contexto e pronto; deixe a divisão do trabalho com ele.
- **Claude dentro do agy:** use o arquivo do modelo Claude.
