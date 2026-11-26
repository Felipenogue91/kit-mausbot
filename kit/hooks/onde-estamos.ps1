# Mostra onde o trabalho parou (versão Windows do onde-estamos.sh). Sem rede, sem LLM. Nunca derruba a sessão.
# Gancho SessionStart: powershell -NoProfile -ExecutionPolicy Bypass -File "%USERPROFILE%\.agents\hooks\onde-estamos.ps1"
# Compatível com o Windows PowerShell 5.1 e com o PowerShell 7.
$ErrorActionPreference = 'SilentlyContinue'
try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch {}

function G { param([Parameter(ValueFromRemainingArguments = $true)] $a) $o = & git @a 2>$null; if ($LASTEXITCODE -ne 0) { return $null }; return $o }
function Linhas($x) { if ($null -eq $x) { return @() }; return @($x) }

try {
  if ((G rev-parse --is-inside-work-tree) -ne 'true') { exit 0 }
  $raiz = G rev-parse --show-toplevel
  if (-not $raiz) { exit 0 }

  # MCPs do agy nesta pasta (worktree nova nasce sem o arquivo local). Só escreve .agents/mcp_config.json, fora do git.
  $sync = Join-Path $HOME '.agents\bin\mcp-sync'
  if (Test-Path $sync) {
    $py = (Get-Command py -ErrorAction SilentlyContinue)
    if ($py) { $job = Start-Job { param($s) & py -3 $s --here } -ArgumentList $sync }
    else { $job = Start-Job { param($s) & python $s --here } -ArgumentList $sync }
    if (Wait-Job $job -Timeout 3) { Receive-Job $job | Out-Host }
    Remove-Job $job -Force
  }

  $branch = G branch --show-current
  Write-Output "## Onde estamos: $(Split-Path $raiz -Leaf)"
  if ($branch) { Write-Output "Branch: $branch" } else { Write-Output "Branch: (HEAD solto)" }
  Linhas (G status -sb) | Select-Object -First 20 | ForEach-Object { Write-Output $_ }
  $hoje = Linhas (G log --since=midnight --oneline) | Select-Object -First 10
  if ($hoje.Count -gt 0) { Write-Output "Commits de hoje:"; $hoje | ForEach-Object { Write-Output $_ } }
  if ($branch) {
    $estado = Join-Path $raiz ("docs/estado/" + ($branch -replace '/', '-') + ".md")
    if (Test-Path $estado) {
      Write-Output "--- $estado ---"
      Get-Content $estado -TotalCount 60 -Encoding UTF8 | ForEach-Object { Write-Output $_ }
    } else {
      Write-Output "Sem arquivo de estado para esta branch ($estado)."
    }
  }

  # --- Branch base (main/master): a local ou origin, a que estiver mais à frente. Sem fetch.
  $base = $null
  foreach ($c in 'main', 'master') { if (G rev-parse -q --verify "refs/heads/$c") { $base = $c; break } }
  if ($base -and (G rev-parse -q --verify "refs/remotes/origin/$base")) {
    & git merge-base --is-ancestor $base "origin/$base" 2>$null
    if ($LASTEXITCODE -eq 0) { $base = "origin/$base" }
  }
  if (-not $base) { exit 0 }
  $nomeBase = $base -replace '^origin/', ''

  # --- Esta branch está desatualizada em relação à base?
  if ($branch -and $branch -ne $nomeBase) {
    $atras = [int](G rev-list --count "HEAD..$base")
    $frente = [int](G rev-list --count "$base..HEAD")
    $pendentes = @(Linhas (G cherry $base HEAD) | Where-Object { $_ -like '+*' }).Count
    $frenteReal = $frente
    if ($frente -gt 0 -and $pendentes -eq 0) { $frenteReal = 0 }
    if ($atras -gt 0) {
      Write-Output ""
      Write-Output "### Atualização: esta branch está $atras commit(s) atrás de $base ($frente à frente)"
      $ferramentas = @()
      $mb = G merge-base HEAD $base
      if ($mb) {
        $ferramentas = @(Linhas (G diff --name-only $mb $base -- .mcp.json .codex/config.toml .claude/settings.json `
              .claude/skills .agents/skills AGENTS.md CLAUDE.md .claude/CLAUDE.md) |
          ForEach-Object { $_ -replace '^((\.claude|\.agents)/skills/[^/]+)/.*', '$1/' } | Sort-Object -Unique | Select-Object -First 15)
        if ($ferramentas.Count -gt 0) {
          Write-Output "Ferramentas/instruções que mudaram em $base desde que esta branch saiu (esta pasta ainda não tem):"
          $ferramentas | ForEach-Object { Write-Output "  - $_" }
        }
      }
      if ($frenteReal -eq 0) {
        Write-Output "Tudo desta branch já está em ${base}: a tarefa parece concluída."
        Write-Output "Agente: antes de começar, sugira a {{NOME}} continuar NESTA MESMA PASTA com uma branch nova a partir de $base"
        Write-Output "(ex.: git switch -c feat/<proxima-tarefa> $base, depois de conferir que não há mudanças pendentes). Só faça com o ok."
      } elseif ($ferramentas.Count -gt 0 -or $atras -ge 20) {
        Write-Output "Agente: antes de começar, avise {{NOME}} e pergunte se quer trazer $base pra esta branch (git merge $base)."
        Write-Output "Não faça o merge sem o ok. Se der conflito, pare e mostre os arquivos em conflito."
      }
    }
  }

  # --- Frentes abertas: todos os worktrees deste repositório.
  $lista = @(); $w = $null
  foreach ($l in (Linhas (G worktree list --porcelain))) {
    if ($l -like 'worktree *') { $w = $l.Substring(9) }
    elseif ($l -like 'branch *') { $lista += , @($w, $l.Substring(18)) }
    elseif ($l -eq 'detached') { $lista += , @($w, '(HEAD solto)') }
  }
  if ($lista.Count -gt 1) {
    Write-Output ""
    Write-Output "### Frentes abertas neste repositório (comparadas com $base)"
    $sumidos = 0
    $raizNorm = (Resolve-Path $raiz).Path
    foreach ($par in $lista) {
      $wt, $b = $par
      if (-not (Test-Path $wt)) { $sumidos++; continue }
      $aqui = ''
      if ((Resolve-Path $wt).Path -eq $raizNorm) { $aqui = ' ← você está aqui' }
      $nome = Split-Path $wt -Leaf
      if ($b -eq $nomeBase) { Write-Output "- $nome [$b] (base)$aqui"; continue }
      if ($b -eq '(HEAD solto)') { Write-Output "- $nome $b$aqui"; continue }
      $a = G rev-list --count "$b..$base"; if ($null -eq $a) { $a = '?' }
      $f = G rev-list --count "$base..$b"; if ($null -eq $f) { $f = '?' }
      $nota = ''
      if ("$f" -eq '0') { $nota = ' · nada novo (concluída?)' }
      $sujo = Linhas (& git -C $wt status --porcelain 2>$null) | Select-Object -First 1
      if ($sujo) { $nota = "$nota · mudanças não commitadas" }
      Write-Output "- $nome [$b]: $a atrás, $f à frente$nota$aqui"
    }
    if ($sumidos -gt 0) {
      Write-Output "($sumidos registro(s) de worktree apontam pra pastas que não existem mais; ver com: git worktree prune --dry-run --verbose)"
    }
  }
} catch {}
exit 0
