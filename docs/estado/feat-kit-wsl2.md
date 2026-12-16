# Estado de feat/kit-wsl2 em 16/12/2026

## Fazendo agora
Teste de continuidade aprovado. Ansible iniciado às 14:01:14 UTC.

## Próximo passo exato
Consultar docker logs kit-wsl2 e dentro do Ubuntu como root, tail -30 /root/base.log. Conferir ambas as rodadas e abrir a interface como lab.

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

## Continuidade aprovada
Após o login o pulso voltou às 13:27:31 UTC, antes de qualquer consulta. Mesma VM 9292 em Running 2 às 13:29:13 e 14:00:30. De 13:29:25 a 13:59:55 UTC foram 31 pulsos em 1830 s e maior intervalo 60 s. Antes desse boot, um registro isolado em 21:26:45 UTC coincidiu com a diferença de oito horas entre os relógios. Não usar esse registro para medir a retomada. Arquivos atividade.log e pulso.log na entrega.

## Ansible
Duas rodadas no WSL2, primeiro changed=8 e depois changed=0, failed=0 em ambas. Node 24.14.0, npm 11.9.0, Python 3.12.3, PyYAML 6.0.1, Git 2.43.0, Ansible Core 2.16.3, CLI e aplicativo 0.1.208. Primeira abertura falhou por falta de libasound.so.2. Adicionada libasound2t64 no playbook no Ubuntu e na branch, mesmo SHA256 a966f2ccf4f7497d2d220220743a3f050d06f542f635297ae151e77ed4c857b2. Repetindo bash lab/rodar.sh em /root. Atualizar lab.iso após desligamento.
