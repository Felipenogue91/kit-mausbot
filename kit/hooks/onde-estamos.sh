#!/usr/bin/env bash
# Mostra onde o trabalho parou. Sem rede, sem LLM. Nunca derruba a sessão.
git rev-parse --is-inside-work-tree >/dev/null 2>&1 || exit 0
raiz=$(git rev-parse --show-toplevel 2>/dev/null) || exit 0
# MCPs do agy nesta pasta (worktree nova nasce sem o arquivo local). Só escreve .agents/mcp_config.json, fora do git.
[ -x "$HOME/.agents/bin/mcp-sync" ] && timeout 10 "$HOME/.agents/bin/mcp-sync" --here 2>/dev/null
branch=$(git branch --show-current 2>/dev/null)
echo "## Onde estamos: $(basename "$raiz")"
echo "Branch: ${branch:-(HEAD solto)}"
git status -sb 2>/dev/null | head -20
hoje=$(git log --since=midnight --oneline 2>/dev/null | head -10)
if [ -n "$hoje" ]; then echo "Commits de hoje:"; echo "$hoje"; fi
if [ -n "$branch" ]; then
  estado="$raiz/docs/estado/$(printf '%s' "$branch" | tr '/' '-').md"
  if [ -f "$estado" ]; then
    echo "--- $estado ---"
    head -60 "$estado"
  else
    echo "Sem arquivo de estado para esta branch ($estado)."
  fi
fi

# --- Branch base (main/master): a local ou origin, a que estiver mais à frente. Sem fetch.
base=""
for c in main master; do
  if git rev-parse -q --verify "refs/heads/$c" >/dev/null 2>&1; then base=$c; break; fi
done
if [ -n "$base" ] && git rev-parse -q --verify "refs/remotes/origin/$base" >/dev/null 2>&1 \
   && git merge-base --is-ancestor "$base" "origin/$base" 2>/dev/null; then
  base="origin/$base"
fi
[ -n "$base" ] || exit 0
nome_base=${base#origin/}

# --- Esta branch está desatualizada em relação à base?
if [ -n "$branch" ] && [ "$branch" != "$nome_base" ]; then
  atras=$(git rev-list --count "HEAD..$base" 2>/dev/null || echo 0)
  frente=$(git rev-list --count "$base..HEAD" 2>/dev/null || echo 0)
  pendentes=$(git cherry "$base" HEAD 2>/dev/null | grep -c '^+')
  if [ "$frente" -gt 0 ] && [ "$pendentes" -eq 0 ]; then frente_real=0; else frente_real=$frente; fi
  if [ "$atras" -gt 0 ]; then
    echo
    echo "### Atualização: esta branch está $atras commit(s) atrás de $base ($frente à frente)"
    mb=$(git merge-base HEAD "$base" 2>/dev/null)
    if [ -n "$mb" ]; then
      ferramentas=$(git diff --name-only "$mb" "$base" -- .mcp.json .codex/config.toml .claude/settings.json \
        .claude/skills .agents/skills AGENTS.md CLAUDE.md .claude/CLAUDE.md 2>/dev/null \
        | sed -E 's#^((\.claude|\.agents)/skills/[^/]+)/.*#\1/#' | sort -u | head -15)
      if [ -n "$ferramentas" ]; then
        echo "Ferramentas/instruções que mudaram em $base desde que esta branch saiu (esta pasta ainda não tem):"
        printf '%s\n' "$ferramentas" | sed 's/^/  - /'
      fi
    fi
    if [ "$frente_real" -eq 0 ]; then
      echo "Tudo desta branch já está em $base: a tarefa parece concluída."
      echo "Agente: antes de começar, sugira a {{NOME}} continuar NESTA MESMA PASTA com uma branch nova a partir de $base"
      echo "(ex.: git switch -c feat/<proxima-tarefa> $base, depois de conferir que não há mudanças pendentes). Só faça com o ok dele."
    elif [ -n "$ferramentas" ] || [ "$atras" -ge 20 ]; then
      echo "Agente: antes de começar, avise {{NOME}} e pergunte se ele quer trazer $base pra esta branch (git merge $base)."
      echo "Não faça o merge sem o ok dele. Se der conflito, pare e mostre os arquivos em conflito."
    fi
  fi
fi

# --- Frentes abertas: todos os worktrees deste repositório.
lista=$(git worktree list --porcelain 2>/dev/null | awk '
  /^worktree /{w=substr($0,10)}
  /^branch /{print w "\t" substr($0,19)}
  /^detached/{print w "\t(HEAD solto)"}')
total=$(printf '%s\n' "$lista" | grep -c .)
if [ "$total" -gt 1 ]; then
  echo
  echo "### Frentes abertas neste repositório (comparadas com $base)"
  sumidos=0
  while IFS=$'\t' read -r w b; do
    [ -n "$w" ] || continue
    if [ ! -d "$w" ]; then sumidos=$((sumidos+1)); continue; fi
    aqui=""; [ "$w" = "$raiz" ] && aqui=" ← você está aqui"
    if [ "$b" = "$nome_base" ]; then
      echo "- $(basename "$w") [$b] (base)$aqui"; continue
    fi
    if [ "$b" = "(HEAD solto)" ]; then
      echo "- $(basename "$w") $b$aqui"; continue
    fi
    a=$(git rev-list --count "$b..$base" 2>/dev/null || echo "?")
    f=$(git rev-list --count "$base..$b" 2>/dev/null || echo "?")
    nota=""
    [ "$f" = "0" ] && nota=" · nada novo (concluída?)"
    sujo=$(git -C "$w" status --porcelain 2>/dev/null | head -1)
    [ -n "$sujo" ] && nota="$nota · mudanças não commitadas"
    echo "- $(basename "$w") [$b]: $a atrás, $f à frente$nota$aqui"
  done <<< "$lista"
  if [ "$sumidos" -gt 0 ]; then
    echo "($sumidos registro(s) de worktree apontam pra pastas que não existem mais; ver com: git worktree prune --dry-run --verbose)"
  fi
fi
exit 0
