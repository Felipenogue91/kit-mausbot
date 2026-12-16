# Estado de feat/kit-wsl2 em 16/12/2026

## Fazendo agora
Ensaio isolado. Windows 11 em instalação. Ainda sem ponto limpo.

## Próximo passo exato
Ver docker logs kit-wsl2 e a tela em http://127.0.0.1:18006. Confirmar a área de trabalho, desligar pelo menu Iniciar e salvar storage inteiro com a VM parada antes de instalar WSL. Depois medir o serviço sem ajustes e com ajustes, reiniciar, repetir o playbook e testar a interface.

## Decisões em aberto
Aguardar evidência antes de converter o kit.

## Feito e verificado
Intel VT-x, virtualização aninhada Y, Docker 29.1.3, porta livre. VM criada em ~/VMs/kit-mausbot com 8 GiB e limite de 10 GiB, 4 CPUs, disco qcow2 esparso de 64 GB. Parar antes de restarem 40 GB livres.

## Operação
Na pasta ~/VMs/kit-mausbot, usar docker start kit-wsl2 para ligar e desligar pelo Windows. Conferir docker inspect -f '{{.State.Status}}' kit-wsl2 antes de mexer nos discos. Para descartar, com a VM desligada, docker rm kit-wsl2 e remover somente a pasta exclusiva da VM, inclusive o ponto limpo se também quiser perdê-lo.

## Material preparado
lab/wsl2 contém base.yml, serviço de pulso, scripts Linux, ajuste.wslconfig e atalho de login. Sintaxe do playbook aceita. A proteção barrou o Linux hospedeiro antes de instalar (changed=0, failed=1 esperado só neste teste negativo). Unidade verificada sem ativação. Mídias WSL 3.0.5 e Ubuntu 24.04.5 x64 em media com SHA256 conferido. Falta executar no convidado.

## Instalação em andamento
Tela do instalador em 84%. Mídia lab.iso na pasta da VM pronta, ainda desconectada. O pacote Debian oficial e a CLI bateram com os hashes. lab/wsl2/conferir.py passou em cinco casos sintéticos, inclusive falhas no começo e no fim. Medir por pelo menos 1800 s com no mínimo 30 registros e no máximo 75 s entre registros, incluindo as bordas. Usar duas marcas de tempo externas ao arquivo.
