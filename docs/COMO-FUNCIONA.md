# Como funciona o Kit MausBot v3

Você conversa com **{{NOME_DO_CHEFE}}** no MausBot. Ele resolve o pedido, chama alguém da equipe ou abre uma sessão de trabalho no Warp. O texto de instalação que você recebeu mostra como começar.

## Como o kit é instalado

Você cola o texto de instalação no app de IA que consegue executar comandos no computador. Ela baixa o kit, lê a [receita](../receita.yaml) e segue os 12 passos. A receita diz quem faz cada passo, o que fazer, como conferir e o que tentar se der erro. Se a instalação parar, a IA guarda o ponto onde parou e confere o que já ficou pronto quando você voltar.

### O que acontece por trás das telas

No Windows 11 x64, a IA inicia `instalar.ps1` no PowerShell. Ele confere o computador, prepara os recursos de virtualização e registra a continuação para o próximo login. Entre com a mesma conta de administrador. A pasta extraída precisa continuar disponível. Se a continuação não aparecer, a IA pode repetir o comando na mesma pasta e consultar `%LOCALAPPDATA%\KitMausBotWSL\instalacao.txt`.

O WSL2 é o recurso que roda Linux dentro do Windows. O instalador usa o pacote da Microsoft e a imagem oficial do Ubuntu 24.04 x64, verificando os downloads antes de instalar. Cria uma distribuição separada, Ubuntu-MausBot. Se outra já usa esse nome em outro caminho, para. No arquivo pessoal `.wslconfig`, ajusta apenas `instanceIdleTimeout` em general e `vmIdleTimeout` em wsl2 para -1. Isso mantém o Linux ativo e vale para outras distribuições também. Se precisar voltar, recupere os valores da cópia indicada pelo aviso e reinicie. O atalho Iniciar Ubuntu MausBot na pasta Inicializar abre o MausBot ao entrar no Windows. Abrir MausBot na área de trabalho abre a janela.

No Ubuntu nativo a IA roda `bash instalar.sh --maquina`. Nos dois casos o Ansible segue a mesma lista, [maquina/base.yml](../maquina/base.yml), para instalar dependências, áudio, Node, o comando e a interface do MausBot. A preparação usa permissão administrativa. No Windows, o restante roda no Ubuntu como **maus**. A IA que conduz o processo pode continuar no Windows e enviar comandos para essa conta. No Mac, a instalação antiga com `bash instalar-mac.sh` continua sem teste.

### Seu perfil e a conferência

No Ubuntu, `bash instalar.sh` lê o perfil na pasta Linux e instala as regras e ferramentas pessoais. Cada arquivo escrito pelo núcleo ganha uma assinatura em `~/.config/kit-mausbot/instalado.json`. Antes de substituir uma edição, o kit guarda o conteúdo anterior ao lado do arquivo, com final `.antes-kit-` e data, e mostra o caminho. Compare as duas versões para aproveitar o que quiser. Para os arquivos gerados pelo mcp-sync, procure as cópias privadas em `~/.config/kit-mausbot/copias-mcp`. As respostas em `conhecer.md` ficam no lugar.

A IA usa `conferir.ps1 -Maquina` no Windows ou `python3 kit/conferir.py --maquina` no Ubuntu nativo para conferir só a preparação. O Windows consulta a lista de distribuições ativas antes de entrar no Linux e acusa diferença acima de um minuto entre os relógios. No fim, sem essa opção, o script confere também a parte pessoal. Código diferente de zero significa que há pendências. Login, celular e confirmação das rotinas exigem as telas da pessoa.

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

- Os quatro textos da instalação manual da v2 deram lugar ao prompt único e à receita. O caminho antigo ficou na versão anterior do kit.
- A parte 💬 do TickTick e o repasse direto de conversas para a memória ficaram fora porque dependiam dos arquivos internos do MausBot.
- Alterações locais no app, serviços paralelos e avisos por endereços privados ficaram fora porque dependiam de uma instalação específica. O kit usa as telas e os comandos oficiais.
- Contas extras, troca automática de conta, vigia de cotas e automações privadas ficaram fora porque eram do computador de origem. O Warp do kit mantém os recursos gerais.
- Busca semântica, Ollama, repowise e Docker ficaram fora da instalação padrão para o kit rodar em máquinas comuns.

## Retomada e confirmação de conta

No Windows, a entrada com `-Assistido` cria `receita-estado.json` junto ao kit antes da autorização se ainda não existir. A janela abre separadamente. O primeiro retorno confirma apenas a solicitação de abertura. Ao voltar, a IA consulta o registro do Windows e confere a máquina antes de repetir qualquer etapa.

O diagnóstico oficial pode informar que o app funciona mesmo na tela inicial sem login. A conferência completa exige também `ia_conectada` igual a `true` no andamento da conta comum em `~/.config/kit-mausbot/receita-estado.json`. Essa informação vem da confirmação da pessoa na tela e pode ficar desatualizada se ela sair da conta depois.

Enquanto o instalador elevado mantém aberto o arquivo de controle, a conferência do Windows devolve 2. Aguarde a janela terminar. O arquivo pode continuar no disco depois da instalação. Só o uso exclusivo pelo processo indica que está em andamento.

## Windows em uso

A IA executa `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\instalar.ps1 -Inventario` na pasta do kit. A consulta pode acordar o Ubuntu. Não instala pacotes nem grava um perfil. A saída separa sistema, ferramenta, caminho, versão, ação e mínimo quando aplicável. Um traço indica ausência. Um programa fora do PATH e do cadastro do Windows pode não aparecer. A IA resume o que será mantido e instalado. As ferramentas opcionais ausentes dependem da escolha da pessoa.

O instalador preserva o Node, Python, Git e Warp do Windows. Os mínimos são WSL 3.0.5, Node 24.14.0 no Ubuntu e 0.1.208 para o comando e para a janela do MausBot, avaliados separadamente. Versões iguais ou superiores ficam. Quando falta uma dependência, o kit usa o instalador da Microsoft, o arquivo oficial do Node, o pacote npm ou o Debian oficial, com verificação de integridade. Versão obrigatória incerta interrompe a instalação. Versão antiga pede SIM na janela. Recusar interrompe essa atualização. Nenhuma conta é necessária para conferir a máquina.

No [Warp do Windows](https://docs.warp.dev/getting-started/supported-shells/), a IA pode abrir o Ubuntu numa aba PowerShell com `wsl.exe -d Ubuntu-MausBot -u maus --cd ~`, sem trocar o terminal padrão. Confira se o til chegou ao fim do comando. Se o terminal omitir o til, retire também o --cd e execute `cd` ao entrar no Ubuntu. A escolha permanente fica em Settings → Features → Session → Startup shell for new sessions → Ubuntu-MausBot. [As configurações de abertura antigas usam a distribuição padrão](https://docs.warp.dev/terminal/sessions/launch-configurations/). Para a conta do kit prefira o comando com -u maus.

Nesse modo use `warp = false` em [instalar]. O warp-sessao rodando no Ubuntu grava configurações no diretório Linux, dispara endereços warp:// via xdg-open e procura janelas Linux com wmctrl. Isso não controla as abas e janelas nativas do Warp do Windows. A abertura automática, a localização e o fechamento das abas de teste ficam indisponíveis. O terminal manual continua disponível e o kit dispensa um segundo Warp.

O atalho Iniciar Ubuntu MausBot abre o app ao entrar. Para desligar, abra Configurações → Aplicativos → Inicialização e desative Iniciar Ubuntu MausBot. O atalho da área de trabalho continua disponível. Ambos usam a mesma trava enquanto o aplicativo está aberto. Se a janela estiver minimizada, clique no ícone do MausBot na barra de tarefas para voltar.

A pergunta de energia aceita Enter para manter ou SIM para retirar o tempo limite de suspensão por inatividade na tomada. Isso pode consumir mais energia. A bateria e a tela mantêm suas configurações. Fechar a tampa e políticas da empresa ainda podem suspender. Para restaurar, a IA roda `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\energia.ps1 -Desfazer` no mesmo plano. O valor anterior em segundos fica em %LOCALAPPDATA%\KitMausBotWSL por plano. Uma alteração manual posterior diferente de zero é preservada.
