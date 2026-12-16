param([switch]$Maquina)
. "$PSScriptRoot\maquina\windows.ps1"
$falha = 0
function Item($nome,$ok,$acao) {
    if ($ok) { Write-Output "ok | $nome" }
    else { Write-Output "falta | $nome | $acao"; $script:falha = 1 }
}
# Um arquivo remanescente sem trava não significa que ainda está instalando.
$trava = "$base\instalador.lock"
if (Test-Path -LiteralPath $trava) {
    try {
        $leitura = [IO.File]::OpenRead($trava)
        $leitura.Dispose()
    } catch [IO.IOException] {
        if (($_.Exception.GetBaseException().HResult -band 65535) -ne 32) { throw }
        $erroAberto = "$base\falhou.txt"
        if ((Test-Path -LiteralPath $erroAberto) -and ([IO.File]::ReadAllText($erroAberto) -eq 'falhou')) {
            Write-Output "Falha na instalacao. Pressione Enter para fechar a janela de erro. Consulte $base\instalacao.txt e repita instalar.ps1 -Assistido na mesma pasta apos resolver a causa."
            exit 1
        }
        Write-Output 'Aguarde. Instalador em andamento. Nao reinicie por conta propria nem repita a instalacao. Siga a janela do instalador e confira de novo quando ela fechar.'
        exit 2
    }
}
# No Windows limpo, o atalho do sistema para wsl.exe pode esperar entrada.
if (!(Test-Path -LiteralPath "$env:ProgramFiles\WSL\wsl.exe")) {
    Write-Output 'falta | WSL | Se o instalador estiver aberto, aguarde. Caso contrario, use instalar.ps1 -Assistido.'
    exit 1
}
# Listar antes de executar qualquer processo Linux.
$ativos = @(wsl.exe --list --running --quiet | ForEach-Object { ($_ -replace '\x00','').Trim() })
Item 'Ubuntu ativo' ($ativos -contains $distro) 'Entre novamente no Windows e confira o atalho de inicio.'
foreach ($arquivo in @($inicio,$app)) {
    $certo = $false
    if (Test-Path -LiteralPath $arquivo) {
        $atalho = (New-Object -ComObject WScript.Shell).CreateShortcut($arquivo)
        $esperado = if ($arquivo -eq $inicio) { $ligar } else { $abrir }
        $certo = $atalho.TargetPath -eq "$env:WINDIR\System32\wsl.exe" -and $atalho.Arguments -eq $esperado
    }
    Item ([IO.Path]::GetFileName($arquivo)) $certo 'Repita instalar.ps1.'
}
$valores = @{}
$secao = ''
if (Test-Path -LiteralPath $cfg) {
    foreach ($linha in [IO.File]::ReadAllLines($cfg)) {
        if ($linha -match '^\s*\[([^\]]+)\]') { $secao = $Matches[1].Trim() }
        elseif ($alvos[$secao] -and $linha -match "^\s*$($alvos[$secao])\s*=") {
            $valores[$secao] = $linha -match '=\s*-1\s*([#;].*)?$'
        }
    }
}
foreach ($s in $alvos.Keys) { Item $alvos[$s] $valores[$s] 'Repita instalar.ps1 e reinicie.' }
if ($ativos -notcontains $distro) { exit 1 }
$opcoes = @()
if ($Maquina) { $opcoes += '--maquina' }
wsl.exe -d $distro -u maus --cd $PSScriptRoot --exec python3 kit/conferir.py --windows ([DateTimeOffset]::UtcNow.ToUnixTimeSeconds()) @opcoes
if ($LASTEXITCODE) { exit $LASTEXITCODE }
if ($Maquina -and !$falha) {
    wsl.exe -d $distro -u maus --cd $PSScriptRoot --exec python3 maquina/andamento.py
    if ($LASTEXITCODE) { exit 1 }
}
exit $falha
