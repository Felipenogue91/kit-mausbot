#!/usr/bin/env bash
# Adaptador para o agy: roda o onde-estamos.sh na pasta do workspace e devolve no formato JSON do hook SessionStart.
entrada=$(cat 2>/dev/null)
dir=$(printf '%s' "$entrada" | jq -r '(.workspacePaths // [])[0] // empty' 2>/dev/null)
dir=${dir#file://}
if [ -n "$dir" ] && [ -d "$dir" ]; then cd "$dir" 2>/dev/null || true; fi
texto=$("$HOME/.agents/hooks/onde-estamos.sh" 2>/dev/null)
if [ -z "$texto" ]; then echo '{}'; exit 0; fi
jq -n --arg t "$texto" '{injectSteps: [{systemMessage: {systemMessage: $t}}]}' 2>/dev/null || echo '{}'
exit 0
