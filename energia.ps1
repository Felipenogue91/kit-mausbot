param([switch]$Desfazer)
. "$PSScriptRoot\maquina\windows.ps1"
function Plano {
    $texto = powercfg.exe /getactivescheme | Out-String
    if ($LASTEXITCODE -or $texto -notmatch '[a-f0-9-]{36}') { throw 'Plano de energia indisponivel.' }
    $Matches[0]
}
function Tomada {
    $dados = powercfg.exe /query $plano SUB_SLEEP STANDBYIDLE | Out-String
    $valores = [regex]::Matches($dados,'0x[0-9a-fA-F]+')
    if ($LASTEXITCODE -or $valores.Count -lt 2) { throw 'Nao encontrei o tempo de suspensao.' }
    [Convert]::ToUInt32($valores[$valores.Count-2].Value.Substring(2),16)
}
$plano = Plano
$arquivo = "$base\energia-$plano.txt"
$atual = Tomada
if ($Desfazer) {
    if (!(Test-Path -LiteralPath $arquivo)) { throw 'Sem copia para este plano.' }
    $destino = [uint32][IO.File]::ReadAllText($arquivo)
    if ($atual -eq $destino) { return }
    if ($atual -ne 0) { throw 'O tempo mudou depois do kit. Mantive a sua escolha.' }
} else {
    if ($atual -eq 0) { Write-Output 'Ja fica acordado na tomada.'; return }
    $sim = Read-Host 'Manter acordado na tomada para o MausBot continuar trabalhando? Gasta mais energia. Na bateria nada muda. Digite SIM ou Enter para manter como esta'
    if ($sim -ne 'sim') { return }
    New-Item -ItemType Directory -Path $base -Force | Out-Null
    [IO.File]::WriteAllText($arquivo,"$atual")
    $destino = 0
}
if ((Plano) -ne $plano -or (Tomada) -ne $atual) { throw 'O plano mudou. Confira novamente.' }
powercfg.exe /setacvalueindex $plano SUB_SLEEP STANDBYIDLE $destino
if ($LASTEXITCODE) { throw 'Windows recusou o novo tempo.' }
powercfg.exe /setactive $plano
if ($LASTEXITCODE -or (Tomada) -ne $destino) { throw 'Confira o plano de energia.' }
Write-Output "Tempo na tomada em segundos: $destino. Zero significa nunca. Para voltar use energia.ps1 -Desfazer."
