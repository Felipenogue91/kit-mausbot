#!/usr/bin/env bash
# Instalador do kit MausBot no Linux.
#
#   bash instalar.sh --maquina    prepara o Ubuntu com Ansible, antes do perfil
#   ./instalar.sh                 instala e liga os timers kit-* (systemd do usuário)
#   ./instalar.sh --sem-agendar   instala e escreve os timers em ~/.config/systemd/user, sem chamar o systemctl
#   ./instalar.sh --desagendar    desliga e apaga só os timers kit-* (o resto fica)
#   ./instalar.sh --perfil ARQ    usa outro perfil.toml (padrão: perfil.toml ao lado deste arquivo)
# Outras opções vão direto para o núcleo (kit/instalar.py): --sem-mcp-sync, --sem-hooks.
set -euo pipefail

AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [[ ${1:-} == --maquina ]]; then exec bash "$AQUI/maquina/preparar.sh"; fi
if [[ $EUID == 0 ]]; then echo "Rode como usuário comum."; exit 1; fi
AGENDAR=1
DESAGENDAR=0
ARGS=()
for a in "$@"; do
  case "$a" in
    --sem-agendar) AGENDAR=0 ;;
    --desagendar) DESAGENDAR=1 ;;
    -h|--help) sed -n '2,9p' "$0"; exit 0 ;;
    *) ARGS+=("$a") ;;
  esac
done

UNIDADES=(kit-ciclo-diario)
DIR_UNIDADES="${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user"

if [ "$DESAGENDAR" = 1 ]; then
  for u in "${UNIDADES[@]}"; do
    systemctl --user disable --now "$u.timer" 2>/dev/null || true
    rm -f "$DIR_UNIDADES/$u.timer" "$DIR_UNIDADES/$u.service"
  done
  systemctl --user daemon-reload
  echo "Timers kit-* desligados e apagados."
  exit 0
fi

PY="$(command -v python3 || true)"
if [ -z "$PY" ]; then
  echo "Falta o Python 3 (3.11 ou mais novo). Instale pelo gerenciador de pacotes (ex.: sudo apt install python3)." >&2
  exit 1
fi
if ! "$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)'; then
  echo "O Python é $("$PY" -V 2>&1); o kit precisa do 3.11 ou mais novo." >&2
  exit 1
fi
command -v git >/dev/null || echo "Aviso: sem git, a medição do ciclo diário e o hook 'onde estamos' não funcionam." >&2

"$PY" "$AQUI/kit/instalar.py" --sistema linux "${ARGS[@]}"

if [ "$AGENDAR" = 0 ]; then
  echo
  echo "--sem-agendar: os timers estão escritos em $DIR_UNIDADES, mas não foram ligados."
  echo "Para ligar depois: rode ./instalar.sh de novo, sem --sem-agendar."
  exit 0
fi

if ! systemctl --user show-environment >/dev/null 2>&1; then
  echo "Aviso: o systemd do usuário não respondeu; os timers ficaram escritos, mas não ligados." >&2
  exit 0
fi
systemctl --user daemon-reload
for u in "${UNIDADES[@]}"; do
  if [ -f "$DIR_UNIDADES/$u.timer" ]; then
    systemctl --user enable --now "$u.timer"
  fi
done
echo
systemctl --user list-timers --all --no-pager 'kit-*' || true
