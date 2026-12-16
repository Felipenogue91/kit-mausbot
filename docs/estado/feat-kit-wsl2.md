# Estado de feat/kit-wsl2 em 16/12/2026

## Fazendo agora
20h07. ponte.ps1 Instalar -Pasta ponte-lab no mesmo Windows após parar a unidade provisória. Repetição sem alterar atalhos, conferir.ps1 -Maquina retornou 0. Reinício solicitado. Próximo passo aguardar o Windows entrar sozinho, conferir uma janela Hosted e uma unidade, repetir atalho, testar Desfazer e Instalar novamente. Corrigida a conferência para buscar o diretório no processo principal.

20h03. Ponte comprovada na VM ligada kit-wsl2-7. Servidor transitório ponte-lab.service, serve --local --data-dir ~/ponte-lab --port 18765 --label Ubuntu-MausBot --no-pair. Ctrl+vírgula, This app, Connect to another computer, link gerado pelo pair no terminal do Ubuntu. Cliente admin em devices, sem conta, opção de tela desligada. PARCIAL.md atualizado. Equipe, memória e mensagens geradas na conta maus em ~/kit7. Próximo passo integrar modo opcional com seus próprios atalhos e testar reinício e reversão.

Retomada da etapa 7, 19h55. Espaço resolvido, início com 107,9 GB livres. VM kit-wsl2-7 ligada no NVMe com mídia de kit e CanalLab, retomada do instalador após reiniciar e pacote Windows SHA256 OK. Em paralelo. Aguardar a instalação na tela. Próxima prova em conta maus com pasta exclusiva ~/ponte-lab e porta 18765. A versão 0.1.208 aceita loopback de outro ambiente em electron/server-probe.mjs. Gravar PARCIAL.md ao ver o resultado do cliente.

## Primeira tentativa
Etapa 7 bloqueada por espaço e conexão local não comprovada. Sem mudança no instalador. Sem login ou acesso externo. Guia docs/Windows-controle.md. Provas em ~/Workspace/runs/2026-12-16-095507-kit-mausbot-wsl2/7-comandar-windows. No Windows o aplicativo nativo 0.1.208 abriu a tela de conexão, Set up later fechou a janela. Em outro disco o Ubuntu com o app Linux aberto não iniciou serve na mesma base. Pilha na aquisição da pasta de dados. ai-memory 3.7.5 respondeu sem agentes. Geração de equipe e mensagens verificada apenas em Linux isolado.

## Próximo passo exato
Aguardar espaço para o ensaio conjunto. Ambos os contêineres parados, código 137. Discos de ensaio descartados, limpo preservado. storage/data.qcow2 agora é uma camada vazia sobre limpo/data.qcow2. Usar SOMENTE kit-wsl2-7, montando a base somente leitura. O contêiner anterior não enxerga a base. Antes de ligar, verificar espaço e mídia temporária /tmp/ponte7/lab.iso, que precisa existir. Para retornar à mídia anterior do laboratório, com ambos parados, copiar ~/VMs/kit-mausbot/lab.iso para /tmp/ponte7/lab.iso. O canal desta rodada usa /tmp/ponte7/canal.py com o nome kit-wsl2-7. O procedimento de partida da etapa 1 se aplica apenas ao disco independente.

Sem abrir rede, iniciar servidor em pasta de teste exclusiva. Conferir a aceitação de localhost pelo cliente antes de trocar atalhos ou migrar dados. Revisão recusou --lan pelo risco de acesso fora da VM. Sem confirmação de vínculo, não chamar para login.

## Etapa 6
Windows usado encerrado. Ubuntu nativo, migração para Linux e Mac adiados. Kit na cópia local, sem publicação. VM kit-wsl2 desligada, exited 0, 48,6 GB livres, limite de 10 GiB, tela em 127.0.0.1. Ponto limpo preservado. Para liberar espaço foram removidos storage antigo, anterior-iniciante1 e anterior-partida. Disco atual com dados fictícios, mídia de ensaio e CanalLab limitado. A mídia tem o primeiro pacote. Em Documents/KitMausBot na conta Lab estão o instalador, o inventário e a conferência revisados.

Windows 11 com Warp, Git, Python e Node 22 preservados. Projeto e Git conferidos por hash. Cópia exata da configuração WSL, limite de memória de 5 GB preservado. Três execuções sem falha, 11 mudanças na primeira, uma ao atualizar Node 22 para 24.14.0 no Ubuntu com SIM, zero na repetição. Tomada 900 para 0, desfazer para 900 e novamente 0, bateria 600. Reinício até Connect an AI to start sem intervenção. Mesmo processo após duplo clique. Se minimizado, use a barra de tarefas. Warp do Windows sem login abriu a pasta pessoal de maus, comando oficial 0.1.208. Automação das abas desligada nesse modo. Versão superior do MausBot simulada. 190 testes e 36 subtestes passaram. Após revisar o guia, 46 testes principais passaram outra vez. Evidências em ~/Workspace/runs/2026-12-16-095507-kit-mausbot-wsl2/6-windows-usado.

## Próximo passo da etapa 6
Em outra etapa, estudar o controle da tela e dos programas do Windows pelo MausBot do Ubuntu. Depois login, equipe, rotinas e celular fora de casa. Sem iniciar nesta entrega.

## Anterior
Etapa 4 encerrada, duas rodadas concluídas. Pacote final 570a70a, Sonnet 5.5 high na conta eni. Windows 11 limpo até a tela de conexão em 16min08s com reinício. Marina deu 4 respostas, 2 colagens, 5 cliques, 1 Enter e nenhum comando. Perfil conferido nos dois sistemas com Marina, America/Manaus e ~/Projetos. Máquina 0 sem reparo, completa 1 por pendências pessoais. Adiamento único preservado nas duas cópias após conferir novamente. A IA retirou um lembrete próprio já vencido. Janela de erro simulada no Windows retornou 1 e execução ativa 2. 32 testes e verificação de dados passaram.

Máquina kit-wsl2 desligada com código 0. Restaram 49 GiB livres. Ponto limpo preservado. Disco de teste da segunda rodada com tarefa limitada CanalLab e mídia de ensaio. Nenhuma conta conectada ou publicação. Evidências e relatório em ~/Workspace/runs/2026-12-16-095507-kit-mausbot-wsl2/5-sonnet-ensaio.

## Etapa 4, primeira rodada
460201e separou a falha da instalação ativa e passou a salvar o avanço após a conferência. f9b2658 isolou Sonnet com um canal para Lab sem elevação. Aos 16min13s, Marina chegou à tela de conexão, 7 respostas, 2 colagens, 3 cliques e 1 Enter. Perfil correto, máquina 0 e completa 1. A repetição da conferência duplicou a pendência de login e mudou a orientação de retomada. 570a70a corrige isso, 32 testes passaram. Discos anteriores preservados exceto storage. Evidências em ~/Workspace/runs/2026-12-16-095507-kit-mausbot-wsl2/5-sonnet-ensaio/evidencias.

## Encerramento da etapa 3
Etapa 3 encerrada com quatro rodadas. Sem aprovação da versão final no Windows limpo. Na quarta, pacote 4152ce2, o Luna medium guiou Ana até a tela de conexão sem pedir comandos manuais. Após o 404 do Ubuntu, o próprio Luna repetiu o instalador na mesma máquina. Depois da pausa, a mesma conversa recebeu o adiamento do login. Conferência completa 1, máquina 0 antes de reparo. O perfil já tinha a pasta pedida, apesar de o Luna dizer o contrário. A pendência de login ficou no registro inicial do Windows. O Luna não atualizou a etapa nem transferiu o andamento ao Ubuntu.

O servidor não encontrou arquivos de Python e depois a mesma versão foi instalada. A correção posterior atualiza a lista em cada tentativa e repete uma vez após 30 segundos em caso de 404. Quatro casos simulados no Ansible local passaram. Não foi testada em nova instalação. O contêiner kit-wsl2 está desligado com código 0. Ponto limpo preservado e 51 GiB livres. O disco de teste atual tem a tarefa CanalLab da conta Lab e a mídia do quarto ensaio. A tarefa requer a mídia e só funciona com o receptor temporário do laboratório. Nada em execução.

## Plano ao fim da etapa 3
Não iniciar quinta rodada com Luna. A próxima etapa combinada é repetir com Sonnet 5.5, depois Ubuntu nativo zerado e mudança de Windows para Linux. Consultar a entrega da etapa 3 antes de preparar nova mídia. A cópia da etapa 2 foi guardada em anterior-iniciante1. Atenção ao limite de espaço antes de restaurar. Não mexer em limpo.

## Histórico da etapa 3
1. Primeira autorização perdida. O instalador assistido passou a devolver o controle sem esperar a janela, com diagnóstico rápido quando o recurso está ausente.
2. Usuária chegou ao app após lembrar que já tinha reiniciado. Adicionado registro automático e confirmação de login separada do diagnóstico de saúde.
3. Luna pediu terminal manual e sugeriu reinício enquanto a janela ainda trabalhava. Acrescentada indicação de instalação em andamento pelo código 2.
4. Ana deu 10 respostas, colou o texto duas vezes, clicou cinco vezes e deu três Enter. Nenhuma conta conectada. Os registros de conversa e as capturas foram transferidos para a entrega, fora do repositório.

## Histórico da etapa 2
Etapa 2 encerrada. VM desligada com código 0 e mídia KITLAB recriada a partir de media. Ponto limpo preservado. Windows 11 restaurado do ponto limpo e instalação testada sem os scripts de lab. Primeira instalação na pasta kit da conta Lab até a tela Connect an AI to start. O instalador retomou por RunOnce. Após desligar e ligar, Ubuntu-MausBot já aparecia Running 2. O script detectou divergência de oito horas, corrigi a hora na VM para UTC. Configuração temporária mesclada, com cópia exata e segunda rodada sem mudanças. Segunda instalação na pasta atual da conta Lab, mesmo Ubuntu, changed=0 failed=0.

## Retomada da etapa 2
Nenhum trabalho em execução. Para rever, ligar a VM pelo guia abaixo, aguardar o login e abrir Abrir MausBot na área de trabalho. A pasta final da conta Lab contém a última entrada e o verificador. No PowerShell, naquela pasta, usar powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\conferir.ps1 -Maquina antes de abrir o Ubuntu. A cópia usada no teste do perfil está em ~/kit-final na conta maus de Ubuntu-MausBot. Logs na pasta pessoal do Windows em provas.txt, pessoal.txt e final.txt.

## Decisões em aberto
Sem login e sem publicação. O Mac e o Ubuntu nativo não foram ensaiados.

## Feito e verificado
Após ajustar o relógio e reiniciar, a conferência da máquina deu 0, sem o comando oficial deu 1 e recuperada deu 0. A edição manual do AGENTS.md foi guardada com aviso. O agendamento repetido deu changed=0 failed=0. Corrigido falso positivo dos conectores. Após nova partida, 20 testes passaram em 1310 milissegundos e a máquina passou. Conferência completa retornou 1 por memória, conectores, IA, equipe, TickTick, rotinas e celular pendentes.

Playbook, entrada Windows, verificador da máquina e da parte pessoal, cópias de segurança e receita integrados. Na VM a versão de kit é a da primeira partida. A pasta atual inclui também a etapa pessoal com Ansible, verificações adicionais e retentativas. A conta Linux de uso é maus.

## Histórico da etapa 1
O disco de teste da primeira etapa foi substituído ao restaurar o ponto limpo. Os dados a seguir documentam a configuração antiga e a operação da VM.
Intel VT-x, nested Y, Docker 29.1.3. VM com 8 GiB e limite de 10 GiB, 4 CPUs, disco qcow2 esparso de 64 GB. Parar antes de restarem 40 GB livres. Ubuntu 24.04.5 x64, WSL 3.0.5 e pacotes oficiais do MausBot conferidos por hash. Sintaxe de base.yml aceita e proteção barrou o Linux hospedeiro. Serviço verificado sem ativação. conferir.py passou em cinco casos sintéticos. Ponto limpo verificado com qemu-img check e compare. Manter serial padrão para o dockur detectar o boot.

## Operação
Na pasta ~/VMs/kit-mausbot, com 18006 livre, docker start kit-wsl2. Abrir http://127.0.0.1:18006 e desligar pelo menu Iniciar. Confirmar exited com docker inspect -f '{{.State.Status}}' kit-wsl2 antes de mexer nos discos. Para voltar ao início, com pelo menos 55 GiB livres e VM parada, preservar o disco atual e restaurar a cópia protegida com os comandos abaixo. Manter lab.iso na pasta.
```bash
cd ~/VMs/kit-mausbot || exit 1
test "$(docker inspect -f '{{.State.Status}}' kit-wsl2)" = exited &&
  mv storage "anterior-$(date +%s)" &&
  mkdir storage &&
  cp --sparse=always limpo/* storage/ &&
  chmod u+w storage/* &&
  qemu-img compare limpo/data.qcow2 storage/data.qcow2
```
Para descartar, com a VM desligada, usar docker rm kit-wsl2 e remover somente a pasta exclusiva ~/VMs/kit-mausbot, inclusive o ponto limpo se também quiser perdê-lo.

## Configuração que iniciou o WSL
Com VMX=Y, o padrão hv_passthrough travou no boot após ativar VirtualMachinePlatform. Resolvido aqui com HV=N e CPU_FLAGS=hypervisor=off. QEMU alertou sobre a combinação com +hypervisor implícito. Preservar esta versão do contêiner. WSL 3.0.5.0, Windows 11 Pro 10.0.26200.8037, uname 6.18.58.1-microsoft-standard-WSL2. O Windows local marcou -08 com hora de parede igual à UTC do PC durante o primeiro pulso. Comparar hora UTC do Linux com UTC do hospedeiro.

## Controle sem ajustes
Às 13:24:04, Ubuntu Stopped 2. Registros 13:22:21 e 13:24:23 UTC, o segundo após consulta dentro da distro. Após boot das 13:24:43, Ubuntu Stopped 2 às 13:26:24. Aplicado C:\lab\a.cmd adjust às 13:26:47 e reiniciado Windows às 13:27. Aguardar login e pelo menos 30 minutos sem abrir a distro antes de read. O comando status usa só a listagem do Windows. Evidência em docker logs kit-wsl2 e C:\lab\report.txt.

Boot 13:27:09, Ubuntu Running 2 e VM active 9292 às 13:29:13 sem abrir o Linux. Início da amostra 13:29:25 UTC. Primeiras capturas e inicio.log em evidencias da entrega. A ferramenta temporária /tmp/kit-monitor.py envia teclas e captura a tela via socket da VM. Também é possível operar pelo navegador local.

## Continuidade aprovada
Após o login o pulso voltou às 13:27:31 UTC, antes de qualquer consulta. Mesma VM 9292 em Running 2 às 13:29:13 e 14:00:30. De 13:29:25 a 13:59:55 UTC foram 31 pulsos em 1830 s e maior intervalo 60 s. Antes desse boot, um registro isolado em 21:26:45 UTC coincidiu com a diferença de oito horas entre os relógios. Não usar esse registro para medir a retomada. Arquivos atividade.log e pulso.log na entrega.

## Ansible
Duas rodadas no WSL2, primeiro changed=8 e depois changed=0, failed=0 em ambas. Node 24.14.0, npm 11.9.0, Python 3.12.3, PyYAML 6.0.1, Git 2.43.0, Ansible Core 2.16.3, CLI e aplicativo 0.1.208. Primeira abertura falhou por falta de libasound.so.2. Adicionada libasound2t64 no playbook no Ubuntu e na branch, mesmo SHA256 a966f2ccf4f7497d2d220220743a3f050d06f542f635297ae151e77ed4c857b2. Depois do ajuste em /root, bash lab/rodar.sh terminou com changed=1 e depois changed=0, failed=0 nas duas. lab.iso atualizada após desligar.

## Abrir a interface da cópia instalada
Usar Executar no Windows da VM (Win+R).
```text
wsl -d Ubuntu -u lab -- /opt/OpenMausBot/openmausbot
```
O aplicativo abriu via WSLg. Maximizar para ver o campo inteiro em 1280x800. Testados clique, teclado, rascunho apagado sem envio, Set up later e Connect an AI. Pelo botão Install ChatGPT plan here o próprio aplicativo instalou a integração no usuário lab e ofereceu Continue with ChatGPT. Paramos aí. Sem credenciais, sem conversa autenticada. Mensagens de erro de componentes da janela e nuvem no terminal não impediram esses passos. O atalho no login inicia o serviço de teste, não abre o MausBot.

## Repetir depois de restaurar o ponto limpo
1. Iniciar o mesmo contêiner, esperar a área de trabalho Lab e executar D:\go.cmd na mídia KITLAB como administrador da VM. Ativa os recursos e reinicia o Windows. A mídia contém só instaladores públicos e scripts de laboratório.
2. Usar C:\lab\a.cmd ubuntu para instalar WSL e importar Ubuntu com versão 2. Depois C:\lab\a.cmd pulse instala e ativa pulso.service. Fechar inclusive a janela de boas-vindas. Após dois minutos usar C:\lab\a.cmd status e só depois C:\lab\a.cmd read. Reiniciar e repetir status.
3. C:\lab\a.cmd adjust copia ajuste.wslconfig para o perfil e cria KitLab.lnk na pasta Inicializar. Reiniciar, aguardar login, verificar status, marcar a hora UTC do PC, esperar mais de 30 minutos e marcar o fim. Consultar status antes de read. Para analisar, passar o arquivo de horários do Linux e as duas marcas UTC a lab/wsl2/conferir.py. Critério de 30 registros em pelo menos 1800 s, sem intervalo acima de 75 s.
4. C:\lab\a.cmd base executa lab/wsl2/rodar.sh na cópia em /root/lab, com duas rodadas. Ver /root/rodada-1.log e /root/rodada-2.log. Como a segunda rodada pode reutilizar o cache, conferir também os programas instalados. Se o índice Ubuntu mudar, verificar as versões antes de refazer o ensaio. O instalador do Ansible usa a versão da distribuição. As dependências indiretas do npm não têm arquivo de trava neste piloto.
5. Na cópia já usada, o arquivo em /root/lab/base.yml contém a correção de áudio. A cópia intermediária em C:\lab é anterior à correção. Não repetir pulse nessa cópia, pois recopia os arquivos antigos. Para repetir do zero usar o ponto limpo e a mídia atualizada. A restauração completa não foi ensaiada.

## Recriar somente o contêiner se necessário
Com os discos do teste parados em storage, mídia na pasta, nome e porta livres, dentro de ~/VMs/kit-mausbot. A imagem foi fixada pelo identificador testado.
```bash
docker run -d --name kit-wsl2 --device=/dev/kvm --memory=10g --memory-swap=10g --cpus=4 --stop-timeout=120 -e VERSION=11 -e MONITOR=/storage/lab.sock -e ARGUMENTS="-drive file=/lab.iso,media=cdrom,readonly=on,if=none,id=lab -device usb-storage,drive=lab" -v "$PWD/lab.iso:/lab.iso:ro" -e VMX=Y -e HV=N -e CPU_FLAGS=hypervisor=off -e NETWORK=user -e RAM_SIZE=8G -e CPU_CORES=4 -e DISK_SIZE=64G -e DISK_FMT=qcow2 -e ALLOCATE=N -e USERNAME=Lab -e VERIFY=Y -p 127.0.0.1:18006:8006 -v "$PWD/storage:/storage" dockurr/windows@sha256:16fd7c39a3e48bb946d29c59dc6015942e5b900a1fa5d7e5552053bfc48ee2ea
```
