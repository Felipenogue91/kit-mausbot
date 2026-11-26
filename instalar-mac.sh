#!/usr/bin/env bash
# Instalador do kit MausBot no Mac. NÃO testado num Mac de verdade (só verificação estática).
#
#   ./instalar-mac.sh                 instala e carrega os agentes kit-* no launchd
#   ./instalar-mac.sh --sem-agendar   instala e escreve os .plist em ~/Library/LaunchAgents, sem chamar o launchctl
#   ./instalar-mac.sh --desagendar    descarrega e apaga só os agentes kit-* (o resto fica)
#   ./instalar-mac.sh --perfil ARQ    usa outro perfil.toml (padrão: perfil.toml ao lado deste arquivo)
# Outras opções vão direto para o núcleo (kit/instalar.py): --sem-mcp-sync, --sem-hooks.
set -euo pipefail

AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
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

AGENTES=(kit-ciclo-diario kit-ticktick-mausbot)
DIR_AGENTES="$HOME/Library/LaunchAgents"
DOMINIO="gui/$(id -u)"

if [ "$DESAGENDAR" = 1 ]; then
  for a in "${AGENTES[@]}"; do
    launchctl bootout "$DOMINIO/$a" 2>/dev/null || true
    rm -f "$DIR_AGENTES/$a.plist"
  done
  echo "Agentes kit-* descarregados e apagados."
  exit 0
fi

# O python3 do macOS sem Xcode pode ser só um atalho que pede para instalar as ferramentas: confere a versão.
PY="$(command -v python3 || true)"
if [ -z "$PY" ] || ! "$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)' 2>/dev/null; then
  echo "O kit precisa do Python 3.11 ou mais novo. Instale pelo python.org ou com 'brew install python'." >&2
  exit 1
fi
command -v git >/dev/null || echo "Aviso: sem git (xcode-select --install), a medição do ciclo diário não funciona." >&2

"$PY" "$AQUI/kit/instalar.py" --sistema mac "${ARGS[@]}"

if [ "$AGENDAR" = 0 ]; then
  echo
  echo "--sem-agendar: os .plist estão em $DIR_AGENTES, mas não foram carregados."
  echo "Para carregar depois: rode ./instalar-mac.sh de novo, sem --sem-agendar."
  exit 0
fi

for a in "${AGENTES[@]}"; do
  p="$DIR_AGENTES/$a.plist"
  [ -f "$p" ] || continue
  plutil -lint "$p" >/dev/null
  launchctl bootout "$DOMINIO/$a" 2>/dev/null || true   # recarrega se já estava
  launchctl bootstrap "$DOMINIO" "$p"
  launchctl enable "$DOMINIO/$a"
done
echo
launchctl list | grep 'kit-' || echo "Nenhum agente kit-* apareceu no launchctl list."
