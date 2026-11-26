---
name: debito-tecnico
description: Anotar no TickTick de {{NOME}} pelo MCP `ticktick`, em qualquer projeto. Débito técnico vai pra lista "Débito técnico" ("anota isso como débito técnico", "joga no débito técnico", "lista meus débitos"). Lembrete vai pro Inbox: quando ele disser "me lembra de...", "me lembra que...", "anota no inbox" ou parecido, é tarefa no TickTick, não memória do agente.
---

# TickTick: débito técnico e lembretes

Registrar no TickTick sem {{NOME}} ter que dizer onde nem como. Dois casos: **débito técnico** (lista "Débito técnico") e **lembrete** (Inbox). Responder em pt-BR, curto: confirmar o que foi anotado em uma ou duas linhas.

## Lembrete ("me lembra de...")

- "Me lembra de X" / "me lembra que X" / "anota no inbox X" = criar tarefa no **Inbox** do TickTick com o que ele falou em seguida. Não é pedido de memória do agente (ai-memory, MEMORY.md).
- **Título:** o que ele pediu, limpo e começando pelo verbo. Ex.: "me lembra de pagar o DAS" → "Pagar o DAS".
- **Data:** só se ele falar quando ("amanhã", "sexta", "dia 10 às 15h"). Converter pra data real no fuso {{FUSO}}. Sem data, fica sem.
- **Descrição:** só se tiver contexto útil da conversa. Sem tag de projeto, a não ser que o lembrete seja sobre o projeto atual.
- Se for claramente débito técnico ("me lembra de refatorar esse módulo"), perguntar em uma linha se vai pro Inbox ou pra "Débito técnico".

# Débito técnico

## Onde anotar

- Lista do TickTick: **"Débito técnico"**. Procurar pelas ferramentas do MCP `ticktick` (listar projetos/listas). Aceitar variação de nome parecida (ex.: "Débitos técnicos", "Tech debt").
- Se a lista não existir: perguntar uma vez se pode criar "Débito técnico" e, com o ok, criar. Depois de criada, atualizar esta seção se ele escolher outro nome ou outro lugar.
- Tag com o nome do projeto (nome da pasta raiz do git, ou da pasta atual se não for repo), em minúsculas. Ex.: `meu-site`.

## Como montar a tarefa

- **Título:** curto e acionável, começando pelo verbo. Ex.: "Trocar overrides openrgb/tuya por light.setup".
- **Descrição:**
  - Projeto e branch (`git branch --show-current`).
  - O que é o débito e por que ficou pra depois.
  - Arquivos envolvidos com caminho absoluto e linha, quando houver.
  - Como resolver, se já se sabe.
- **Prioridade:** a que {{NOME}} disser. Sem indicação, usar média. Alta só se ele falar em risco, bug em produção ou "urgente".
- Sem data de vencimento, a menos que ele peça.
- Tirar o contexto da conversa atual. Só perguntar se não der pra entender qual é o débito.

## Listar ou fechar

- "Lista meus débitos" / "o que tem de débito aqui": buscar as tarefas da lista, filtrar pela tag do projeto atual (ou todas, se ele pedir) e mostrar em lista curta.
- Concluir ou apagar tarefa: só com o ok dele na conversa.

## Se o MCP falhar

- Sem as ferramentas do `ticktick` ou pedindo autenticação: avisar que falta login.
  - Claude Code: `/mcp` → ticktick → autorizar.
  - Codex: `codex mcp login ticktick`.
  - O MCP vem do mcp-sync (`~/.agents/mcp/global.json`). Não cadastrar MCP por fora.
- Não salvar o débito em outro lugar (arquivo, memória) sem ele pedir.
