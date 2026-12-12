# Kit MausBot

Instale uma IA de terminal e cole o [PROMPT.md](PROMPT.md) na conversa com ela. Esse é o começo da instalação no Linux, no Mac e no Windows.

| Seu computador | Como abrir |
|---|---|
| Linux | Abra o Terminal, siga o guia de instalação de uma das IAs abaixo e abra a IA na sua pasta pessoal. |
| Mac | Abra o app Terminal, siga o guia de instalação de uma das IAs abaixo e abra a IA na sua pasta pessoal. |
| Windows | Abra o PowerShell, siga as instruções para Windows de uma das IAs abaixo e abra a IA na sua pasta pessoal. |

Escolha só uma. Para abrir, digite `claude`, `codex` ou `agy` no terminal. Entre na sua conta quando a IA pedir. [Claude Code](https://code.claude.com/docs/en/quickstart) · [Codex](https://learn.chatgpt.com/docs/codex/cli) · [Antigravity CLI (agy)](https://antigravity.google/docs/cli/tutorial)

## O que você vai fazer

- Copie o texto inteiro do [PROMPT.md](PROMPT.md) e cole na IA que você acabou de abrir.
- Diga seu nome, seu fuso e a pasta dos seus projetos. A IA baixa o kit, segue a [receita de instalação](receita.yaml) e mostra o que conferiu.
- Quando ela pedir sua parte, faça o que está na tela e diga “pronto”. Isso acontece ao abrir o MausBot, autorizar o terminal, entrar nas suas contas e parear o celular. Senhas vão na tela de login do serviço.
- No fim, abra o MausBot e converse com **{{NOME_DO_CHEFE}}**. O chefe chega com nome e foto de fábrica, começa a te conhecer e pede seu ok antes de ligar as rotinas. Você pode trocar o nome e a foto.

Se a conversa cair, abra outra e cole o mesmo prompt. A IA lê o arquivo de andamento da instalação e confere de onde pode continuar.

## O que fica pronto

Você ganha uma equipe de bots no MausBot, um chefe que organiza o dia com você, memória compartilhada entre as IAs de terminal e integração com o TickTick. As sessões de trabalho abrem no Warp. No celular, você acompanha as tarefas no TickTick e fala com o chefe pelo app do MausBot.

Veja o [manual do sistema](docs/COMO-FUNCIONA.md) para entender as rotinas, as sessões e a memória. O [andamento](docs/ANDAMENTO.md) registra o que já foi feito e o que falta validar.

## Apêndice · caminho manual da v2

Estes eram os passos para quem baixava a **versão 2** e instalava por conta própria. Use os arquivos da v2 se precisar repetir esse caminho.

1. Copie `perfil.exemplo.toml` para `perfil.toml` e preencha nome, fuso, frentes e pasta dos projetos.
2. Na pasta do kit, rode `./instalar.sh` no Linux, `./instalar-mac.sh` no Mac ou `powershell -ExecutionPolicy Bypass -File .\instalar.ps1` no Windows.
3. No bot padrão do MausBot, cole os quatro textos da pasta `prompts/` daquela versão, um de cada vez. Eles preenchiam o perfil, montavam a equipe, criavam as rotinas e ligavam as contas.
4. Confira com `kit-status` e veja se o briefing chega no horário combinado no dia seguinte.
