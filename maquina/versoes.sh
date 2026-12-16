#!/bin/bash
# Mesmos executáveis de sistema que o Ansible vai usar. Nunca herdar o PATH do Windows.
set -eu
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
decidir() {
    if [[ -z $1 ]]; then echo instalar
    elif [[ ! $2 =~ ^v?[0-9]+\.[0-9]+\.[0-9]+$ ]]; then echo perguntar
    elif dpkg --compare-versions "${2#v}" lt "$3"; then echo atualizar
    else echo usar; fi
}
for ferramenta in node openmausbot desktop; do
    caminho=$(command -v "$ferramenta" || :)
    versao=''
    minimo=0.1.208
    if [[ $ferramenta == desktop ]]; then
        caminho=/opt/OpenMausBot/openmausbot
        versao=$(dpkg-query -W -f='${Version}' openmausbot 2>/dev/null || :)
        if [[ ! -x $caminho ]]; then
            if [[ -z $versao ]]; then caminho=''; else versao=''; fi
        fi
    else
        if [[ $ferramenta == node ]]; then minimo=24.14.0; fi
        if [[ -n $caminho ]]; then
            versao=$(timeout 12 "$caminho" --version 2>/dev/null || :)
        fi
    fi
    acao=$(decidir "$caminho" "$versao" "$minimo")
    printf '%s|%s|%s|%s|%s\n' "$ferramenta" "${caminho:--}" "${versao:--}" "$acao" "$minimo"
done
