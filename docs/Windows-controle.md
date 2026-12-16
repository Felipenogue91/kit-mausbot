# Windows pelo celular • ensaio de 16/12/2026

O atalho do kit abre o aplicativo Linux. Ver a janela no Windows não dá aos bots o controle dos aplicativos do Windows. Não habilite o controle de entrada no Wayland do WSL. O driver do aplicativo Windows x64 opera na sessão do Windows. Só contar com ele com o computador acordado, a sessão aberta e o aplicativo rodando. Falta validar a sessão bloqueada.

## Opções oficiais

- Servidor próprio no Ubuntu e aplicativo Windows como cliente. Mantém equipe e conversas no Ubuntu. Em **+ → Connect to another computer**, o vínculo precisa ser de proprietário. O código de telefone só dá conversa e aprovações. A documentação avisa que o cliente recusa localhost. Usar a rede local inteira amplia o alcance do servidor. Não ativar no kit.
- Dois aplicativos de computador exigem Tailscale nas duas pontas com a mesma conta e MagicDNS. O modo antigo com código de seis dígitos foi encerrado. My Cloud muda o local onde ficam os bots. O aplicativo Windows sozinho também muda esse local.
- Quando houver uma conexão aprovada, mostrar **Let …'s bots use this computer**. Só ligar com autorização consciente para ver a tela e controlar outros programas, inclusive fora das pastas escolhidas. O conteúdo pode ir para a IA. Manter terminal e pastas desmarcados. Evitar **Make … my home**, que pode emprestar o computador automaticamente. Para interromper, desligar a mesma chave ou pausar na bandeja. Remover o vínculo em Devices.

## Celular • instruções para a IA que acompanha a instalação

Somente após autorização para acesso de fora, sem túnel anterior, usando a mesma conta Linux, pasta de dados e porta do servidor validado. Confirmar com a pessoa a conta MausBot e o código recebido por e-mail. Separar do login do provedor de IA. No Ubuntu, usar `openmausbot login --relay`. Reiniciar a mesma instância com `--relay` acrescentado a `serve`, sem iniciar uma segunda. Serviço não imprime QR. No terminal local usar `openmausbot pair --phone --port 18765` se essa for a porta validada. Não registrar nem fotografar o QR. Se o Relay ficar indisponível, não oferecer um QR de rede local como acesso externo.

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

Revisar o plano, preservar bots existentes e conferir as permissões. Só após aprovação da proposta, aplicar e conferir o chefe, a foto e os bots.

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

## Limite observado no laboratório

Versão 0.1.208. Com o aplicativo Linux em execução, a tentativa de servir a mesma base em outra porta falhou ao reservar a pasta. Para um novo diagnóstico na conta de teste, usar uma pasta inédita, sem dados pessoais. Em um terminal interativo do Ubuntu, rodar `openmausbot serve --local --port 18765 --data-dir "$HOME/ensaio-servidor" --label Ubuntu-MausBot`. Manter o código só na tela. Conferir com `openmausbot devices --port 18765 --data-dir "$HOME/ensaio-servidor"`. Encerrar com Ctrl+C ao terminar. Não usar esse diretório vazio como migração.

O cliente Windows abriu **Connect an AI to start** e a janela fechou após **Set up later**. A aceitação do endereço local e o empréstimo ainda não foram confirmados. Se o aplicativo recusar o endereço, parar. O modo de rede não foi autorizado para este teste. Não trocar o atalho nem ativar o acesso pelo telefone nessa situação.
