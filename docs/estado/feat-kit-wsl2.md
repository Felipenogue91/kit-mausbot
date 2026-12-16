# Estado de feat/kit-wsl2 em 16/12/2026

## Fazendo agora
Login automático confirmado. Medição das 13:29:25 às 13:59:55 UTC. Não abrir a distro nesse intervalo.

## Próximo passo exato
Após 13:59:55 UTC executar no Windows C:\lab\a.cmd status e depois C:\lab\a.cmd read. Salvar docker logs kit-wsl2 e analisar os horários do Linux com conferir.py. Em seguida C:\lab\a.cmd base e testar a interface como usuário lab.

## Decisões em aberto
Aguardar evidência antes de converter o kit.

## Feito e verificado
Intel VT-x, nested Y, Docker 29.1.3. VM com 8 GiB e limite de 10 GiB, 4 CPUs, disco qcow2 esparso de 64 GB. Parar antes de restarem 40 GB livres. Ubuntu 24.04.5 x64, WSL 3.0.5 e pacotes oficiais do MausBot conferidos por hash. Sintaxe de base.yml aceita e proteção barrou o Linux hospedeiro. Serviço verificado sem ativação. conferir.py passou em cinco casos sintéticos. Ponto limpo verificado com qemu-img check e compare. Manter serial padrão para o dockur detectar o boot.

## Operação
Na pasta ~/VMs/kit-mausbot, com 18006 livre, docker start kit-wsl2. Abrir http://127.0.0.1:18006 e desligar pelo menu Iniciar. Confirmar exited com docker inspect -f '{{.State.Status}}' kit-wsl2 antes de mexer nos discos. Para voltar ao início, com pelo menos 55 GiB livres e VM parada, preservar o disco atual e restaurar a cópia protegida com os comandos abaixo. Manter lab.iso na pasta.
```bash
cd ~/VMs/kit-mausbot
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
