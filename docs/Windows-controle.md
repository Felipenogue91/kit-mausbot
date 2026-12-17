# Windows pelo celular

**Pareamento local confirmado no Windows 11 x64 com OpenMausBot 0.1.208.** Sem conta, o aplicativo Windows reconheceu o servidor do Ubuntu, ofereceu a chave de controle da tela e voltou conectado após reiniciar. Ver, clicar e digitar por IA e o uso do celular fora de casa ainda dependem de teste com conta.

## Para quem instala

A IA conduz as etapas no PC. A pessoa escolhe se quer emprestar a tela. Use apenas num computador e numa conta pessoal de confiança. Na configuração padrão do servidor próprio, outros programas locais que alcançam a porta podem agir como proprietário. Não habilite em computador compartilhado, nem encaminhe as portas.

1. Após a conferência da máquina, feche o MausBot do Linux se estiver aberto. Se ainda não conectou uma IA, pode passar diretamente ao modo Windows. Se já usa a equipe antiga, preserve o modo atual até decidir sobre a mudança. O novo servidor usa uma pasta separada no Ubuntu. Conversas e bots do aplicativo antigo continuam lá, sem migração automática. Nada é copiado para o Windows.
2. No aplicativo do Windows, escolha **Set up later**. Abra as configurações com **Ctrl + vírgula**. No laboratório ligamos **Advanced mode** e abrimos **This app → Your computers → Connect to another computer**. O botão de mais da lista de conversas cria bots e conversas.
3. Cole em **Link or address** o link de uso único mostrado pela IA no terminal local. Confira **Ubuntu-MausBot**, **This computer** e o endereço local. Clique em **Connect to Ubuntu-MausBot**. Não cole o link na conversa. Se o vínculo já aparecer, use **Switch**. Não confunda o link do computador com o QR do telefone.
4. Deixe a chave **Let Ubuntu-MausBot’s bots use this computer** desligada até decidir. Para permitir, abra a aba **This computer**, volte a **This app → Your computers**, leia o aviso e ative a chave do servidor escolhido. Isso permite ver a tela e interagir com aplicativos, mesmo fora das pastas selecionadas. Conteúdo visível pode chegar ao provedor de IA. Deixe terminal e pastas desmarcados. Não escolha **Make Ubuntu-MausBot my home**, que pode emprestar a máquina automaticamente. Para interromper, desligue a mesma chave ou pause na bandeja.
5. Selecione a aba **Ubuntu-MausBot** antes de conectar a IA e deixe essa aba ativa ao sair. Na outra aba você cria uma equipe do Windows. No dia a dia abra **Abrir MausBot**. O atalho do fabricante **OpenMausBot** sozinho não inicia o Ubuntu. Se já estiver minimizado, volte pela barra de tarefas.

## Para a IA que acompanha a instalação

Na pasta extraída completa e atual do kit, usando PowerShell comum da mesma pessoa após instalar.ps1. Em uma instalação antiga até a tela de conexão, usar a nova pasta do kit com os scripts atualizados, preservando o perfil e o andamento anteriores. Não repetir a preparação do Ubuntu se já estiver pronto.

- Execute `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\ponte.ps1 Instalar`. Reaproveita o aplicativo por usuário em %LOCALAPPDATA%\\Programs\\openmausbot. Se faltar, baixa o instalador oficial 0.1.208 x64 e confere SHA256. Se houver uma instalação em outro local, confira antes de prosseguir. O Instalador mantém os dois atalhos do kit e guarda cópias das versões alteradas fora da Inicialização. Repetir o comando atualiza a entrada e preserva o servidor.
- Se faltar pareamento, abra **uma janela local separada** com `Start-Process powershell.exe -ArgumentList '-NoProfile -NoExit -ExecutionPolicy Bypass -File ".\ponte.ps1" Parear' -WorkingDirectory $PWD.Path`. Não capture a saída. Peça para copiar apenas o link local e fechar a janela depois. Se expirar, repita só esta etapa. Não envie o link a terceiros.
- Execute `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\conferir.ps1 -Maquina`. Com a ponte ativa, confira servidor, cliente administrador, dois atalhos e uma janela na aba local correta. O comando não confirma que a chave da tela foi ligada. Verifique a escolha na interface. A conferência completa sem -Maquina inclui as pendências pessoais.
- Para desfazer, desative o empréstimo na tela. Para também revogar o pareamento, escolha **Remove** na aba local e confira os dispositivos no servidor. Execute `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\ponte.ps1 Desfazer` e feche o cliente Windows. Para o serviço do kit e restaura os destinos dos dois atalhos. Preserva o programa, a pasta de dados e, se não revogado, o vínculo. Não altera outras opções de início automático escolhidas pela pessoa no aplicativo.

### Como funciona

A conta Linux maus usa `~/MausBot-servidor` por padrão. Só no laboratório, para reutilizar a base da primeira prova, foi usado `-Pasta ponte-lab`. O modo local abre uma unidade temporária de usuário com `openmausbot serve --local --port 18765 --data-dir "$HOME/MausBot-servidor" --label Ubuntu-MausBot --no-pair`. O atalho repõe a unidade ao entrar no Windows. As portas 18765 e 18766 ficaram em 127.0.0.1. O controle do Windows usa o cliente nativo, sem alterar a proteção do Wayland. O Windows precisa estar acordado, com sessão aberta e aplicativo rodando. Tela bloqueada não foi testada.

A mensagem sobre localhost do guia oficial também ocorre se nada responder ou se o endereço apontar para o próprio aplicativo. A [verificação da versão testada](https://github.com/milind-soni/OpenMausBot/blob/v0.1.208/electron/server-probe.mjs#L124-L144) aceita outro ambiente. Se falhar, confira a aba, o registro com `journalctl --user -u kit-mausbot-ponte` e a CLI com o destino explícito. Não ligue a rede local inteira. Dois aplicativos ligados como computadores separados exigiriam Tailscale com a mesma conta e MagicDNS. My Cloud muda onde os bots ficam. O aplicativo Windows sozinho também mudaria esse local.

## Celular • instruções para a IA que acompanha a instalação

Somente após autorização para acesso de fora, sem túnel anterior, usando a mesma conta Linux, pasta de dados e porta do servidor validado. Confirmar com a pessoa a conta MausBot e o código recebido por e-mail. Separar do login do provedor de IA. O lançador entregue mantém somente o acesso local. Em uma futura sessão autorizada, com a pasta de dados do servidor indicada explicitamente, usar no Ubuntu `openmausbot login --relay --data-dir "$HOME/MausBot-servidor"`. Não usar o login de túnel. Será preciso incluir `--relay` na partida dessa mesma instância e reiniciá-la, sem iniciar uma segunda. Confirmar antes que a versão aceita as opções com a pasta escolhida e conferir a conexão do Relay. Serviço não imprime QR. No terminal local usar `openmausbot pair --phone --port 18765 --data-dir "$HOME/MausBot-servidor"` se essa for a porta validada. Não registrar nem fotografar o QR. Se o Relay ficar indisponível, não oferecer um QR de rede local como acesso externo.

A pessoa abre MausBot no celular, escolhe ler o QR, permite a câmera e confirma o nome do servidor. Desligar o Wi-Fi, pedir ao chefe pelo celular para abrir o Bloco de Notas do Windows, clicar na área de texto e escrever “Olá do celular” sem salvar. Conferir a frase na tela do Windows e a resposta pelo celular. Verificar `openmausbot devices --port 18765`. Para revogar, usar `openmausbot devices revoke ID --port 18765` para aquele aparelho e retirar `--relay` da partida para encerrar o acesso de fora.

O plano individual gratuito inclui computador e celular. Não há cobrança separada publicada para Relay nessa documentação. A disponibilidade depende do serviço e a IA pode ter custo próprio. Alertas pagos e Cloud são outros recursos.

## Fontes oficiais

[Computadores](https://github.com/milind-soni/OpenMausBot/blob/main/docs/multi-device.md) · [Aplicativos](https://github.com/milind-soni/OpenMausBot/blob/main/docs/desktop-companion.md) · [Servidor](https://github.com/milind-soni/OpenMausBot/blob/main/docs/self-hosting.md) · [Controle](https://github.com/milind-soni/OpenMausBot/blob/main/docs/computer-use-integration.md) · [Permissões](https://github.com/milind-soni/OpenMausBot/blob/main/docs/feature-flags.md) · [Relay](https://github.com/milind-soni/OpenMausBot/blob/main/docs/phone-relay-server.md) · [iPhone](https://github.com/milind-soni/OpenMausBot/blob/main/docs/ios-companion.md) · [Planos](https://mausbot.com/pricing)

## Sequência de conferência para a IA no Ubuntu

Somente com o servidor certo selecionado, com a IA conectada e o perfil real revisado. Estes comandos pressupõem o servidor de ensaio na porta 18765. Não direcionar uma equipe de exemplo à conta real. Se faltar modelo, parar. Se houver outro servidor, conferir o destino antes de qualquer mudança.

```bash
export PATH="$HOME/.local/bin:$PATH"
export OMB_PORT=18765
openmausbot whoami
openmausbot doctor --json
openmausbot models
ai-memory doctor
kit-status
mcp-sync --check
```

Na área do servidor, verificar **Plugins → MCP servers → Add server**. Conferir o bloco mcpServers local sem expor credenciais, manter desligada a importação paralela do Claude Code e conferir Connected e as ferramentas de cada conector. O TickTick pode pedir outra autorização. Na pasta da receita, após confirmar o perfil e os conectores, seguir em etapas.

```bash
kit-gerar-equipe --perfil perfil.toml
p="$HOME/.config/kit-mausbot"
openmausbot team apply "$p/equipe-mausbot.yaml" --dry-run
```

Revisar o plano, preservar bots existentes e conferir as permissões. O exemplo propôs modelos Claude e acesso amplo para alguns bots. Se a pessoa escolheu ChatGPT, ajustar o plano aos modelos de fato disponíveis e repetir a prévia. Depois do empréstimo, conferir no chefe qual computador foi escolhido. A indicação de computador local no plano não comprova controle do Windows. Só após aprovação da proposta, aplicar e conferir o chefe, a foto e os bots.

```bash
openmausbot team apply "$p/equipe-mausbot.yaml"
openmausbot team apply "$p/equipe-mausbot.yaml" --check
openmausbot bots
python3 kit/mausbot/gerar_rotinas.py --perfil perfil.toml
```

Esperar código zero e No changes na conferência. Para cada bot, comparar o arquivo gerado com as rotinas existentes. Enviar só as faltantes, preservando o identificador entre tentativas. Exemplo para uma mensagem inteiramente nova, quando houver arquivo do chefe com o nome padrão, depois de autorizar uso da IA.

```bash
openmausbot send "Rgbode" --task new --title "Criar minhas rotinas" --message-file "$p/rotinas-Rgbode.md" --send-id kit-rotinas-rgbode-v1
```

Guardar o identificador da conversa. Usar `openmausbot messages "Rgbode" --task "$conversa"` com esse identificador e inspecionar no app cada horário, fuso e estado pausado. Para o TickTick, completar a autorização pessoal conforme a receita e testar a leitura antes de ligar qualquer rotina. Só marcar celular após a resposta pelo celular fora do Wi-Fi.
