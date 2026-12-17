#!/bin/bash
export PATH="$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin"
for programa in npm git python3 ansible-playbook warp-terminal claude codex agy ai-memory; do
    localizacao=$(command -v "$programa")
    acao=usar
    versao=-
    if [[ -z $localizacao ]]; then
        case $programa in
            npm|git|python3|ansible-playbook) acao=instalar ;;
            *) acao=perguntar ;;
        esac
    else
        versao=$(timeout 5 "$localizacao" --version 2>/dev/null | head -1)
    fi
    printf '%s|%s|%s|%s\n' "$programa" "${localizacao:--}" "${versao:-desconhecida}" "$acao"
done
