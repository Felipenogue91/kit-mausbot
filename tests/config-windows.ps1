# Exercita somente uma configuração temporária.
. "$PSScriptRoot\..\maquina\windows.ps1"
$cfg = Join-Path $env:TEMP ("kit-config-" + [Guid]::NewGuid())
$anterior = @'
# manter
[wsl2]
memory=4GB
vmIdleTimeout = 500 # minha nota
[experimental]
autoMemoryReclaim=gradual
'@
[IO.File]::WriteAllText($cfg,$anterior)
if (!(Ajustar-Config)) { throw 'Faltou mesclar' }
$depois = [IO.File]::ReadAllText($cfg)
foreach ($trecho in @('# manter','[wsl2]','memory=4GB','vmIdleTimeout = -1 # minha nota','[experimental]','autoMemoryReclaim=gradual','[general]','instanceIdleTimeout=-1')) {
    if (!$depois.Contains($trecho)) { throw "Faltou $trecho" }
}
if (Ajustar-Config) { throw 'Mudou pela segunda vez' }
$copias = @(Get-Item "$cfg.antes-kit-*")
if ($copias.Count -ne 1 -or [IO.File]::ReadAllText($copias[0].FullName) -cne $anterior) { throw 'Copia anterior incorreta' }
Write-Output 'ok | .wslconfig preservado, copia exata e segunda rodada sem mudancas'
