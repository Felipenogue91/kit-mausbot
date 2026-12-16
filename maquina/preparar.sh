#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
. /etc/os-release
if [[ $ID != ubuntu || $VERSION_ID != 24.04 || $(uname -m) != x86_64 || ! -d /run/systemd/system ]]; then
  echo 'Use Ubuntu 24.04 x64 com systemd.' >&2
  exit 1
fi
if [[ $EUID != 0 ]]; then
  exec sudo bash "$PWD/preparar.sh" "$(id -un)"
fi
usuario=${1:?Inicie instalar.sh como usuário comum}
extra=()
if [[ ${2:-} == --wsl ]]; then
  [[ $usuario == maus && ${WSL_DISTRO_NAME:-} == Ubuntu-MausBot ]]
  grep -qi wsl2 /proc/sys/kernel/osrelease
  extra=(-e distribuicao_kit=true -e "aprovadas=${3:-nenhuma}")
else
  [[ $(id -u "$usuario") != 0 ]]
fi
export DEBIAN_FRONTEND=noninteractive
if ! command -v ansible-playbook >/dev/null || ! /usr/bin/python3 -c 'import apt'; then
  apt-get -o Acquire::Retries=3 update
  apt-get install -y ansible-core python3-apt
fi
ansible-playbook -i localhost, base.yml -e "usuario=$usuario" "${extra[@]}"
