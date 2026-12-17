param(
    [Parameter(Position=0,Mandatory=$true)]
    [ValidateSet('Instalar','Abrir','Parear','Conferir','Desfazer')][string]$Acao,
    [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Pasta
)
$Acao = [Globalization.CultureInfo]::InvariantCulture.TextInfo.ToTitleCase($Acao.ToLowerInvariant())
. "$PSScriptRoot\maquina\windows.ps1"
$exe = "$env:LOCALAPPDATA\Programs\openmausbot\OpenMausBot.exe"
$diretorio = "$base\ponte"
$estado = "$base\ponte-ativa.txt"
$lock = [Threading.Mutex]::new($false,'Local\KitMausBotPonte')
if (!$lock.WaitOne(90000)) { throw 'Outra janela esta preparando o MausBot.' }
try {
    if (Test-Path -LiteralPath $estado) {
        $anterior = [IO.File]::ReadAllText($estado).Trim()
        if ($anterior -notmatch '^[a-zA-Z0-9_-]+$' -or ($Pasta -and $Pasta -cne $anterior)) {
            throw 'Confira a pasta do servidor. Nenhuma mudanca feita.'
        }
        $Pasta = $anterior
    } elseif ($Acao -eq 'Desfazer') { return }
    elseif ($Acao -ne 'Instalar') { throw 'Primeiro execute ponte.ps1 Instalar.' }
    elseif (!$Pasta) { $Pasta = 'MausBot-servidor' }

    if ($Acao -eq 'Instalar') {
        if (!(Test-Path "$base\Linux") -or !(Test-Path $inicio) -or !(Test-Path $app)) {
            throw 'Conclua instalar.ps1 e confira a maquina antes de ativar a ponte.'
        }
        if (!(Test-Path -LiteralPath $exe)) {
            if (Get-Process OpenMausBot -ErrorAction SilentlyContinue) { throw 'Confira o local do aplicativo ja aberto.' }
            $pacote = "$base\OpenMausBot-0.1.208-setup.exe"
            if (!(Test-Path -LiteralPath $pacote)) {
                curl.exe -fsSL --retry 3 -o "$pacote.part" https://github.com/milind-soni/OpenMausBot/releases/download/v0.1.208/OpenMausBot-0.1.208-setup.exe
                if ($LASTEXITCODE) { throw 'Falha no download do aplicativo Windows.' }
                Move-Item "$pacote.part" $pacote
            }
            if ((Get-FileHash $pacote).Hash -ne '8504e9e8319e95a01a07f908c83d6db3fc32db8a508b1d21e224d9ffc5b2e55f') {
                throw 'Pacote Windows diferente do oficial.'
            }
            $p = Start-Process $pacote -ArgumentList '/S' -Wait -PassThru
            if ($p.ExitCode -or !(Test-Path $exe)) { throw 'Confira o instalador do MausBot Windows.' }
        }
        if ([version](Get-Item $exe).VersionInfo.ProductVersion -lt [version]'0.1.208') {
            throw 'Atualize o MausBot pelo aplicativo antes de continuar.'
        }
        New-Item -ItemType Directory -Force "$diretorio\maquina" | Out-Null
        if ($PSScriptRoot -ne $diretorio) {
            foreach ($f in @('ponte.ps1','maquina\windows.ps1','maquina\ponte.sh')) {
                Copy-Item -LiteralPath "$PSScriptRoot\$f" -Destination "$diretorio\$f" -Force
            }
        }
    }
    wsl.exe -d $distro -u maus --cd $diretorio --exec bash maquina/ponte.sh $Acao $Pasta
    if ($LASTEXITCODE) { throw 'Confira o servidor Ubuntu-MausBot antes de continuar.' }
    if ($Acao -eq 'Parear') { return }
    if ($Acao -eq 'Desfazer' -or $Acao -eq 'Instalar') {
        if ($Acao -eq 'Desfazer') {
            Move-Item $estado "$estado.desativada-$([DateTime]::Now.Ticks)"
        } else { [IO.File]::WriteAllText($estado,$Pasta) }
        Atualizar-Destino
        Criar-Atalho $inicio $ligar
        Criar-Atalho $app $abrir
        if ($Acao -eq 'Desfazer') {
            Write-Output 'Partida Linux restaurada. Feche o aplicativo Windows. Dados preservados.'
            return
        }
    }
    $janelas = @(Get-Process OpenMausBot -ErrorAction SilentlyContinue | Where-Object { $_.Path -eq $exe -and $_.MainWindowHandle -ne 0 })
    if ($Acao -eq 'Conferir') {
        if ($janelas.Count -ne 1) { throw 'Confira a janela do MausBot no Windows.' }
        if ($janelas[0].MainWindowTitle -notlike '*127.0.0.1:18765*') {
            throw 'Selecione Ubuntu-MausBot no Windows e confira de novo.'
        }
        Write-Output "ok | uma janela Windows | $($janelas[0].MainWindowTitle)"
    } elseif (!$janelas.Count) { Start-Process $exe }
} finally {
    $lock.ReleaseMutex()
    $lock.Dispose()
}
