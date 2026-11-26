# Adaptador para o agy no Windows: roda o onde-estamos.ps1 na pasta do workspace e devolve no formato JSON
# do hook SessionStart do agy. Mesmo papel do onde-estamos-agy.sh, sem depender do jq.
$ErrorActionPreference = 'SilentlyContinue'
try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch {}
try {
  $entrada = [Console]::In.ReadToEnd()
  $dir = $null
  if ($entrada) {
    $j = $entrada | ConvertFrom-Json
    if ($j.workspacePaths -and $j.workspacePaths.Count -gt 0) { $dir = [string]$j.workspacePaths[0] }
  }
  if ($dir) {
    $dir = $dir -replace '^file:///?', ''
    $dir = [Uri]::UnescapeDataString($dir)
    if (Test-Path $dir) { Set-Location $dir }
  }
  $texto = (& powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'onde-estamos.ps1') | Out-String).Trim()
  if (-not $texto) { Write-Output '{}'; exit 0 }
  $saida = @{ injectSteps = @(@{ systemMessage = @{ systemMessage = $texto } }) }
  Write-Output ($saida | ConvertTo-Json -Depth 6 -Compress)
} catch { Write-Output '{}' }
exit 0
