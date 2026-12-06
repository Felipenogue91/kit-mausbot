# Kit MausBot

Este kit monta no seu computador uma equipe de assistentes de IA que trabalham juntos: um chefe que conversa com você, uma secretária que organiza o seu TickTick, um bot que programa, um que testa os seus sites, um que planeja lançamentos e, se você quiser, um time de conteúdo. Também deixa pronto o "ciclo do dia": de manhã o computador mede o que está pendente nos seus projetos, a secretária organiza o dia e o chefe manda um resumo.

Funciona no Linux, no Mac e no Windows. Você não precisa saber programar: são 4 passos.

## O que você precisa ter antes

- **MausBot** instalado e aberto (o app onde os bots vivem). Ele vem zerado; o kit enche.
- **Python 3.11 ou mais novo** (o instalador confere e avisa).
  - Windows: baixe no python.org e marque "Add python.exe to PATH".
  - Mac: python.org ou `brew install python`.
  - Linux: normalmente já vem.
- **Git** (para o ciclo do dia olhar seus projetos). Windows: git-scm.com. Mac: `xcode-select --install`.
- **Node.js** (para dois dos MCPs, as "tomadas" que dão ferramentas aos bots: navegador e documentação).
- Opcional: **Warp** (o terminal onde o bot Dev abre as sessões de código), **Claude Code**, **Codex**, **agy**, **TickTick**.

## Passo 1: preencher o seu perfil

1. Nesta pasta, faça uma cópia de `perfil.exemplo.toml` com o nome `perfil.toml`.
2. Abra o `perfil.toml` num editor de texto (Bloco de Notas, TextEdit, qualquer um) e troque os exemplos pelos seus dados: seu nome, seu fuso, suas frentes (as áreas da sua vida, como "Trabalho" e "Casa"), a pasta dos seus projetos.
3. Salve.

O texto fica entre aspas. As linhas que começam com `#` são explicações e podem ficar.

## Passo 2: rodar o instalador

Abra o terminal nesta pasta e rode o do seu sistema:

| Sistema | Comando |
|---|---|
| Linux | `./instalar.sh` |
| Mac | `./instalar-mac.sh` |
| Windows (PowerShell) | `powershell -ExecutionPolicy Bypass -File .\instalar.ps1` |

Ele copia tudo para a sua pasta pessoal, cria os comandos (`ciclo-diario`, `warp-sessao`, `ticktick-diario`...), liga os ganchos nos programas de IA que você tiver instalados e agenda as duas tarefas automáticas:

- `kit-ciclo-diario`: a medição do dia, às 06:15 (dá para mudar no perfil).
- `kit-ticktick-mausbot`: a cada 3 minutos, leva as etapas dos chats do MausBot para o TickTick.

Se algum arquivo seu já existia, o instalador guarda a versão antiga ao lado, com `.antes-kit-<data>` no nome. Pode rodar de novo quantas vezes quiser.

Quer instalar sem agendar nada? Use `--sem-agendar` (no Windows, `-SemAgendar`). Quer tirar só os agendamentos depois? `--desagendar` (no Windows, `-Desagendar`).

## Passo 3: colar os prompts no MausBot

Abra a pasta `prompts/` e cole cada texto no MausBot, na conversa com o bot padrão, nesta ordem. Espere um terminar antes do próximo.

1. `1-perfil.md`: o MausBot entrevista você e monta o seu perfil (precisa da skill distilly; ele avisa como instalar).
2. `2-equipe.md`: cria os bots a partir do `equipe.yaml`. Os opcionais (time de conteúdo e vault de notas) ele pergunta.
3. `3-automacoes.md`: cria as rotinas da manhã, o briefing do dia e o da semana, a triagem do vault e a revisão mensal da memória. Boa noite e a conferência mensal de SEO vêm pausadas: ele pergunta se você quer ligar.
4. `4-contas.md`: conecta o TickTick e o e-mail e confere se tudo está funcionando.

Senha você digita só na tela de login de cada serviço, nunca no chat.

## Passo 4: conferir no dia seguinte

Na manhã seguinte, por volta das 07:00, o chefe da equipe manda o briefing do dia. Se não chegar, rode `kit-status` no terminal: ele mostra o que está agendado e se a medição rodou.

Para entender como as peças conversam depois de instaladas (quem faz o quê, o dia, a memória, o que pede o seu ok), leia `docs/COMO-FUNCIONA.md`.

## O que vem no kit

| Pasta ou arquivo | O que é |
|---|---|
| `perfil.exemplo.toml` | o modelo do seu perfil |
| `equipe.yaml` | os bots e as instruções de cada um |
| `automacoes.yaml` | as rotinas automáticas |
| `prompts/` | os 4 textos para colar no MausBot |
| `docs/COMO-FUNCIONA.md` | o manual do sistema depois de instalado |
| `kit/skills/` | habilidades extras dos agentes (escrever briefing por modelo, advisor, débito técnico, revisar memória, voz da marca) |
| `kit/skills/TERCEIROS.md` | skills de outras pessoas e de onde instalar |
| `kit/warp/` | o `warp-sessao`, que abre sessões de código no Warp |
| `kit/ticktick/` | as etapas das sessões de IA no TickTick e o diário |
| `kit/ciclo/` | a medição do dia e a trava da secretária |
| `kit/lancador/` | o método de lançamento (vai para a sua pasta de projetos) |
| `kit/vault/` | um vault de notas vazio, com as pastas prontas (opcional) |
| `verificar-dados.sh` | confere que nenhum dado pessoal ficou no kit (para quem for passar o kit adiante) |

## Se der problema

- **"Falta o Python" ou "precisa do 3.11"**: instale o Python novo e rode o instalador de novo.
- **"não está no PATH"**: os comandos do kit ficam em `~/.local/bin`. Peça ao MausBot: "acrescenta ~/.local/bin ao meu PATH".
- **No Mac, o Dev não acha a janela do Warp**: em Ajustes do Sistema > Privacidade e Segurança > Acessibilidade, permita o app que roda o MausBot.
- **No Windows, o horário do diário sai errado**: rode `py -m pip install --user tzdata`.
- **Quero desfazer**: rode o instalador com `--desagendar` e apague a pasta `~/.agents/kit`. As cópias `.antes-kit-*` têm os seus arquivos de antes.

## O que ainda não foi testado

O instalador do Linux foi testado de ponta a ponta. Os do Mac e do Windows foram escritos pela documentação e conferidos só por leitura automática do código (sem uma máquina de verdade). Se algo não funcionar no seu Mac ou Windows, mande a mensagem de erro para quem te passou o kit.
