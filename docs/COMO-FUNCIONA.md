# Como funciona o Kit MausBot v3

Você conversa com **{{NOME_DO_CHEFE}}** no MausBot. Ele resolve o pedido, chama alguém da equipe ou abre uma sessão de trabalho no Warp. O [LEIA-ME](../LEIA-ME.md) mostra como começar.

## Como o kit é instalado

Você cola um texto na sua IA de terminal. Ela baixa o kit, lê a [receita](../receita.yaml) e segue os 12 passos. A receita diz quem faz cada passo, o que fazer, como conferir e o que tentar se der erro. Se a instalação parar, a IA guarda o ponto onde parou e confere o que já ficou pronto quando você voltar.

Você usa o [MausBot oficial](https://www.openmausbot.com/download). Na primeira autorização do terminal, compare o código que aparece nele com o do app e permita no app. A IA usa a CLI oficial, o comando `openmausbot`, para conferir a conexão e montar a equipe. Ela primeiro te mostra o plano, depois aplica e confere se o app ficou como previsto. Se esse caminho falhar, a opção **+ → Import…** do app permite importar a equipe e conferir os ajustes de cada bot pela tela.

A IA pede a cada bot que crie as próprias rotinas pausadas. Quando você terminar as boas-vindas, o chefe mostra o que pode ligar e espera seu ok.

## Seu chefe e a equipe

O chefe começa com o nome e a foto do perfil de exemplo. Ele avisa uma vez que você pode trocar os dois. O modo de fábrica é de bode zoeiro. Ele ajuda primeiro, zoa depois. No começo, pergunta se você prefere palavrão liberado ou zoeira limpinha e se tem algum assunto proibido.

As piadas vão ganhando a sua cara conforme ele conhece suas manias, o que você adia e o seu jeito de trabalhar. Ele guarda o que funcionou e os assuntos proibidos na própria memória, em `memory/zoeira.md`, e lê o clima antes de brincar.

O chefe atende o pedido que você trouxe e vai fazendo uma pergunta de cada vez. Se você deixar uma resposta para depois, ele pode retomar amanhã. Quando tiver o suficiente, monta seu perfil com a distilly, mostra o resultado e combina quais rotinas ligar.

| Quem | O que faz |
|---|---|
| {{NOME_DO_CHEFE}} | Faz a ponte entre você, a equipe e as sessões no Warp |
| Secretária | Organiza o TickTick e prepara a lista de hoje |
| Dev | Prepara o trabalho de código na pasta certa |
| QA | Testa seus sites no navegador |
| Lançador | Planeja lançamentos com o método do kit |
| Time de conteúdo e BRAIN | Ajudam com conteúdo e com o arquivo de notas, se você usar essas peças |

Cada bot recebe só as conexões de que precisa, como TickTick ou acesso ao navegador. A composição vem de `equipe.yaml`.

## Do pedido à entrega no Warp

Antes de abrir a sessão, o chefe combina com você o modelo de IA quando você ainda não escolheu um. O pedido escrito para a sessão inclui **O que já existe**, para a IA aproveitar o trabalho anterior. Dá para abrir uma sessão só de leitura, estimar o tempo por trabalhos parecidos ou reabrir uma etapa cortada. A aba vem na cor do programa, com verde para Codex, azul para agy e amarelo para Claude Code.

Ao fechar uma etapa, a sessão registra o resultado e as checagens em `RESULTADO.md`. A última linha diz onde você vê o que ficou pronto. O arquivo `PRONTO` avisa ao chefe que já pode ler a entrega. Quem quiser ver os comandos encontra os detalhes no [manual do Warp](../kit/warp/README.md).

## Como o seu dia roda

Com as rotinas ligadas, estes são os horários de fábrica. Os seus horários podem ser combinados nas boas-vindas.

| Quando | O que acontece |
|---|---|
| 06:00 | A Secretária revisa no TickTick as tarefas das sessões no terminal e sinaliza as que precisam de você. |
| 06:15 | O computador mede o que está pendente nos seus projetos, sem chamar IA. |
| 06:20 | A Secretária prepara o Hoje do TickTick. Ela respeita as datas que você já marcou. |
| 07:00 | O chefe manda o resumo do dia. |
| Segunda, 07:10 | O chefe manda o resumo da semana. |
| Dia 1, 09:00 | O chefe propõe revisar a própria memória e espera seu ok. |
| Quando você escolher | Triagem do arquivo de notas, conferência de SEO e boa noite são opções do kit. |

O computador usa seus próprios agendamentos para a medição. As rotinas dos bots estão em `automacoes.yaml` e você pode ver ou pausar cada uma no MausBot. O chefe usa o período de silêncio combinado. O padrão é das 22h às 7h.

O TickTick recebe as etapas das sessões no terminal e, se você usa um arquivo de notas, o diário guarda as etapas concluídas. Pelo celular, o app do TickTick mostra as suas tarefas e o do MausBot dá acesso à equipe depois do pareamento. A passada das 06:00 traz só as sessões de terminal. A parte 💬, que levava os chats do MausBot para o TickTick, fica para a v3.1 pela CLI oficial.

## Onde o sistema lembra

- **Memória compartilhada.** O ai-memory entra na instalação padrão. Ele guarda contexto de projeto e ajuda a continuar o trabalho entre IAs. A busca funciona sem a camada de busca semântica, que exigiria mais recursos da máquina.
- **Regras e ferramentas compartilhadas.** Claude Code, Codex e agy usam o mesmo `AGENTS.md` e as mesmas skills, que são instruções para tarefas específicas. Os conectores do terminal têm uma fonte única em `~/.agents/mcp/global.json`. O `mcp-sync` leva as mudanças para os programas instalados.
- **Memória do chefe.** Preferências e detalhes das conversas ficam na memória dele. O perfil montado nas boas-vindas é a parte que ele pode mostrar para você conferir.
- **Em cada projeto.** As entregas e decisões ficam na pasta do trabalho. O TickTick guarda o que falta fazer.

O chefe pode organizar o trabalho que você pediu e rodar as conferências. Para publicar, mandar mensagens para outras pessoas, gastar, apagar ou mudar permissões de bots, ele pede o seu ok.

## O que saiu e por quê

- Os quatro textos da instalação manual da v2 deram lugar ao prompt único e à receita. O caminho antigo está no apêndice do LEIA-ME.
- A parte 💬 do TickTick e o repasse direto de conversas para a memória ficaram fora porque dependiam dos arquivos internos do MausBot.
- Alterações locais no app, serviços paralelos e avisos por endereços privados ficaram fora porque dependiam de uma instalação específica. O kit usa as telas e os comandos oficiais.
- Contas extras, troca automática de conta, vigia de cotas e automações privadas ficaram fora porque eram do computador de origem. O Warp do kit mantém os recursos gerais.
- Busca semântica, Ollama, repowise e Docker ficaram fora da instalação padrão para o kit rodar em máquinas comuns.
