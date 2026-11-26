<#
Instalador do kit MausBot no Windows. NÃO testado num Windows de verdade (só verificação estática).

  powershell -ExecutionPolicy Bypass -File .\instalar.ps1                 instala e registra as tarefas kit-*
  powershell -ExecutionPolicy Bypass -File .\instalar.ps1 -SemAgendar     instala e escreve os XML das tarefas, sem chamar o schtasks
  powershell -ExecutionPolicy Bypass -File .\instalar.ps1 -Desagendar     apaga só as tarefas kit-* do Agendador
  powershell -ExecutionPolicy Bypass -File .\instalar.ps1 -Perfil ARQ     usa outro perfil.toml
Também aceita --sem-agendar e --desagendar, como no Linux e no Mac.
#>
[CmdletBinding()]
param(
  [switch]$SemAgendar,
  [switch]$Desagendar,
  [string]$Perfil = '',
  [Parameter(ValueFromRemainingArguments = $true)][string[]]$Resto = @()
)
$ErrorActionPreference = 'Stop'
$Aqui = Split-Path -Parent $MyInvocation.MyCommand.Path
$Tarefas = @('kit-ciclo-diario', 'kit-ticktick-mausbot')
$PastaXml = Join-Path $env:USERPROFILE '.config\kit-mausbot\agendamento'

$Extra = @()
foreach ($r in $Resto) {
  switch ($r) {
    '--sem-agendar' { $SemAgendar = $true }
    '--desagendar' { $Desagendar = $true }
    default { $Extra += $r }
  }
}

if ($Desagendar) {
  foreach ($t in $Tarefas) {
    & schtasks.exe /Delete /TN $t /F 2>$null | Out-Null
    Remove-Item -LiteralPath (Join-Path $PastaXml "$t.xml") -ErrorAction SilentlyContinue
  }
  Write-Host 'Tarefas kit-* apagadas do Agendador de Tarefas.'
  exit 0
}

# Python 3.11+: o lançador "py" vem com o instalador do python.org; senão, "python".
$Py = $null
$PyArgs = @()
if (Get-Command py -ErrorAction SilentlyContinue) { $Py = 'py'; $PyArgs = @('-3') }
elseif (Get-Command python -ErrorAction SilentlyContinue) { $Py = 'python' }
if (-not $Py) {
  Write-Error 'Falta o Python 3.11 ou mais novo. Instale pelo python.org (marque "Add python.exe to PATH").'
  exit 1
}
& $Py @PyArgs -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)'
if ($LASTEXITCODE -ne 0) {
  Write-Error 'O Python instalado é mais velho que o 3.11. Instale uma versão nova pelo python.org.'
  exit 1
}
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
  Write-Warning 'Sem git (git-scm.com), a medição do ciclo diário e o hook "onde estamos" não funcionam.'
}
# O Python do Windows não traz a base de fusos horários; o pacote tzdata resolve (sem ele, vale o fuso do PC).
& $Py @PyArgs -c 'import zoneinfo; zoneinfo.ZoneInfo("America/Sao_Paulo")' 2>$null
if ($LASTEXITCODE -ne 0) { Write-Warning 'Sem a base de fusos: rode "py -m pip install --user tzdata" para o fuso do perfil valer.' }

$Nucleo = @((Join-Path $Aqui 'kit\instalar.py'), '--sistema', 'windows')
if ($Perfil) { $Nucleo += @('--perfil', $Perfil) }
& $Py @PyArgs @Nucleo @Extra
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

if ($SemAgendar) {
  Write-Host ''
  Write-Host "-SemAgendar: os XML das tarefas estão em $PastaXml, mas não foram registrados."
  Write-Host 'Para registrar depois: rode o instalador de novo, sem -SemAgendar.'
  exit 0
}

foreach ($t in $Tarefas) {
  $xml = Join-Path $PastaXml "$t.xml"
  if (-not (Test-Path -LiteralPath $xml)) { continue }
  & schtasks.exe /Create /TN $t /XML $xml /F | Out-Null
  if ($LASTEXITCODE -ne 0) { Write-Warning "não consegui registrar a tarefa $t (schtasks saiu com $LASTEXITCODE)" }
}
Write-Host ''
foreach ($t in $Tarefas) { & schtasks.exe /Query /TN $t 2>$null }
