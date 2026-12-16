#!/bin/bash
# Serviço transitório. A entrada do Windows é a única responsável pela partida.
set -eu
[[ ${WSL_DISTRO_NAME:-} == Ubuntu-MausBot && $(id -un) == maus ]]
[[ $2 =~ ^[a-zA-Z0-9_-]+$ ]]
cd "$HOME"
umask 077
dir="$HOME/$2"
unit=kit-mausbot-ponte.service
exec 9>"$HOME/.kit-ponte.lock"
flock -w 75 9
ativo() { systemctl --user is-active --quiet "$unit"; }
pronto() {
    local sockets grupo pid
    sockets=$(ss -H -ltnp 'sport = :18765')
    [[ $sockets == *'127.0.0.1:18765 '* && $sockets != *$'\n'* && $sockets =~ pid=([0-9]+), ]] || return 1
    pid=${BASH_REMATCH[1]}
    grupo=$(systemctl --user show -p ControlGroup --value "$unit")
    [[ $grupo == */"$unit" ]] && grep -Fqx "0::$grupo" "/proc/$pid/cgroup" &&
        grep -Fzxq "$dir" "/proc/$(systemctl --user show -p MainPID --value "$unit")/cmdline"
}
case "$1" in
    Desfazer)
        if ativo; then systemctl --user stop "$unit"; fi
        exit 0 ;;
    Abrir|Instalar)
        if ! ativo; then
            if [[ -n $(ss -H -ltn 'sport = :18765 or sport = :18766') ]]; then
                echo 'Porta local em uso. Preserve o outro programa.' >&2
                exit 1
            fi
            mkdir -p "$dir"
            systemd-run --user --collect --unit="$unit" /usr/local/bin/openmausbot serve \
                --local --port 18765 --data-dir "$dir" --label Ubuntu-MausBot --no-pair
        fi
        for n in {1..60}; do
            pronto && break
            ativo || break
            sleep 1
        done ;;
    Conferir|Parear) ;;
    *) exit 2 ;;
esac
if ! pronto; then
    echo 'Servidor local do kit indisponível. Confira journalctl --user -u kit-mausbot-ponte.' >&2
    exit 1
fi
args=(--port 18765 --data-dir "$dir")
if [[ $1 == Parear ]]; then
    exec openmausbot pair "${args[@]}" --label Windows
fi
lista=$(openmausbot devices "${args[@]}")
echo 'ok | servidor local Ubuntu-MausBot'
if grep -Eq 'MausBot on Windows[[:space:]]+admin' <<<"$lista"; then
    echo 'ok | aplicativo Windows pareado. Confira a aba e a permissao de tela no aplicativo.'
else
    echo 'Falta parear o Windows. Use ponte.ps1 Parear.'
    if [[ $1 == Conferir ]]; then exit 1; fi
fi
