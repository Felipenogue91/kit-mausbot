# Estado de feat/kit-wsl2 em 16/12/2026

## Fazendo agora
Etapa 3 retomada com critério corrigido. Ferramentas embutidas aceitas se não trazem informação externa nem agem no PC. Luna medium respondeu 5 a 2 + 3. Quatro tentativas reais de editar e ver imagem dentro e fora de /work falharam antes do acesso por ausência de ambiente. Login montado só para leitura. Em /tmp/kit3/ev ficam os registros. Rodada 1 encerrada antes do reinício. Aprovação sumiu e o verificador demorou no atalho wsl.exe. Luna pediu terminal manual. A entrada -Assistido solicita uma janela e retorna, a receita antecipa a autorização e o verificador detecta WSL ausente. 22 testes passaram. Conversa em /tmp/kit3/ev/r1a.jsonl. Kit em Documents\KitMausBot. Ana já informou Downloads e dados do perfil.

## Próximo passo exato
Rodada 3 encerrada. Ana seguiu um comando manual após instruções de navegação. O arquivo automático foi lido, mas o Luna pediu reinício durante a instalação. Ao saber da janela ativa pediu espera. Depois confirmou máquina e pediu para abrir o atalho. Aplicativo aberto e conferência independente 0. Não fez conferência completa ao adiar login. Agora há trava exclusiva, retorno 2 durante instalação e orientação para assumir comandos e conferir mesmo sem login. Resta só a rodada 4. Verificar disco4.txt antes da partida, gerar mídia, repetir preparação do laboratório e usar r4a e r4b. Entregar mesmo se falhar. Rascunhos e registros em /tmp/kit3.

## Histórico posterior à rodada 2
Rodada 2 terminada. A máquina passou com código 0 sem reparo na tela de login. A segunda conversa pediu o pacote e dados de novo, confundiu a leitura local com o Windows e retomou após Ana dizer que já havia reiniciado. A conferência completa saiu 1. Marcou IA ok mesmo sem login. O doctor respondeu ok e um motor disponível. Corrigido com confirmação explícita de login mais diagnóstico do aplicativo. O modo assistido cria estado mínimo antes de abrir a janela. 24 testes passaram. Preparar rodada 3 após comparar disco3.txt, gerar mídia com midia.sh e usar r3a e r3b para as conversas.

## Histórico da segunda rodada
Rodada 2 a partir de disco comparado. Pacote 813322a em Downloads, UTC e Lab limitado verificados. Ana informou Downloads, kit.zip, Ana, São Paulo, pasta sugerida, não ao Warp e pronto. Primeira conversa encerrada em /tmp/kit3/ev/r2a.jsonl. Confirmou a janela, Enter caiu no OneDrive, clicou no título do instalador e repetiu Enter. Após o reinício confirmou de novo. A instalação retomou. Luna salvou perfil, mas esqueceu o estado. Não suprir por fora. Aguardar fim na tela com /tmp/kit-screen2.py e rodar python3 lab/iniciante/luna.py rodada /tmp/kit3/ev/r2b.jsonl em terminal interativo. Responder só como Ana. A ferramenta pede sim ao operador para cada comando. Rodar lab/iniciante/revisar.py sobre as conversas, conferir a máquina e desligar. Se a retomada falhar, garantir estado mínimo no instalador e repetir do limpo. Restam duas novas rodadas possíveis.
O primeiro pronto da rodada 1 entrou por turn/steer durante wait_agent, sem agente extra. Não aparece na contagem de entrada do arquivo bruto. Para preparar cada disco limpo, rodar preparar.ps1 como administrador a partir da mídia, reiniciar e conferir UTC antes de corrigir. EnableLUA estava desligado na imagem original. CanalLab usa porta 17631 no loopback do contêiner. A pasta /tmp/kit3/ev contém evidências ainda a transferir para a entrega. Depois desta etapa vêm Sonnet 5.5, Ubuntu nativo zerado e mudança de Windows para Linux.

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
