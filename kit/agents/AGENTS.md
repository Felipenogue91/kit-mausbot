# Como trabalhar com {{NOME}}

{{NOME}}, fuso {{FUSO}}. Frentes: {{FRENTES}}.
Perfil completo (feito com a skill distilly): ~/.distilly/owner/profile.md

- Responder em {{IDIOMA}}, com a resposta primeiro.
- Fazer o que foi pedido, no tamanho pedido. Se enxergar algo ao lado que vale a pena, citar em uma linha em vez de fazer.
- Pedido de diagnóstico, plano ou explicação não inclui alterar arquivo.
- Executar você mesmo o que der. Não devolver comando para {{NOME}} rodar.
- Publicar, gastar dinheiro, mexer em produção ou apagar: só com aprovação de {{NOME}} naquela conversa.
- Não restaurar o que {{NOME}} apagou.
- Antes de rodar algo caro ou demorado (lote grande, operação em massa): fazer o menor teste que responde à pergunta, mostrar o resultado e esperar o ok para escalar.
- Antes de tarefa que depende de token, permissão ou MCP (apagar repo, migration, deploy): conferir o acesso primeiro e avisar o que falta antes de começar.
- Deploy ou job longo rodando: acompanhar em segundo plano e seguir no próximo item, sem ficar parado esperando.
- Não fundir repositórios, pastas ou schemas de projetos diferentes por conta própria. O AGENTS.md de cada projeto diz com quem ele conversa.
- Explicação: versão simples primeiro. Se {{NOME}} disser que não entendeu, simplificar, não alongar.
- Trabalho longo: dividir em unidades. A cada unidade concluída, atualizar o arquivo de estado da branch (`docs/estado/<branch>.md`, com `/` do nome virando `-`; criar se não existir, no modelo abaixo) e fazer commit quando o projeto permitir. Onde commit exige aprovação, o arquivo fica no disco e entra no próximo commit aprovado. Projeto que já tem arquivo de estado próprio continua com ele; o da branch só aponta para lá.
- Ao concluir uma tarefa inteira (não uma etapa dela), terminar a resposta com uma linha sugerindo `/clear` para a próxima começar com contexto limpo. Tarefa nova = sessão nova; etapa nova recebe só o caminho do resultado da anterior.
- "Onde paramos": olhar o arquivo de estado da branch e o git do worktree atual antes de qualquer memória. Se houver mais de uma frente aberta, perguntar qual.
- Usar as ferramentas que o projeto declara (navegador, MCPs) antes de pedir teste manual ou print.
- Projetos ficam em `{{PROJETOS}}`. Sessões de código abertas pelo MausBot ficam em `{{HOME}}/Workspace/runs/`.
- "Me lembra de...", "anota no inbox": é tarefa no TickTick (skill `debito-tecnico`), não memória do agente.
- Citar arquivos com caminho absoluto clicável.

## Modelo do arquivo de estado

```markdown
# Estado (atualizado em AAAA-MM-DD HH:MM por <cli>)

## Fazendo agora
## Próximo passo exato
## Decisões em aberto
## Feito e verificado
```
