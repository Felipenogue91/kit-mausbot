param([switch]$Retomar, [switch]$Assistido, [switch]$Inventario, [switch]$Elevado)
. "$PSScriptRoot\maquina\windows.ps1"
. "$PSScriptRoot\maquina\inventario.ps1"
if ($Inventario) { Inventario; return }
function Pacote($nome,$url,$hash) {
    $arquivo = "$base\$nome"
    if (Test-Path -LiteralPath "$PSScriptRoot\$nome") { $arquivo = "$PSScriptRoot\$nome" }
    if (!(Test-Path -LiteralPath $arquivo)) {
        Write-Host "Baixando $url"
        curl.exe -fL --retry 3 -o "$arquivo.part" $url
        if ($LASTEXITCODE) { throw "Falha ao baixar $nome" }
        Move-Item -LiteralPath "$arquivo.part" -Destination $arquivo
    }
    if ((Get-FileHash -LiteralPath $arquivo).Hash -ne $hash) { throw "Confira $arquivo. Assinatura SHA256 diferente." }
    return $arquivo
}
function Instalar {
    $os = Get-CimInstance Win32_OperatingSystem
    if ([int]$os.BuildNumber -lt 22000 -or $env:PROCESSOR_ARCHITECTURE -ne 'AMD64') { throw 'Use Windows 11 x64 e PowerShell de 64 bits.' }
    if (!(Get-CimInstance Win32_ComputerSystem).HypervisorPresent -and !(Get-CimInstance Win32_Processor).VirtualizationFirmwareEnabled) { throw 'Ative a virtualizacao no firmware do computador.' }
    if ([IO.DriveInfo]::new($base.Substring(0,3)).AvailableFreeSpace -lt 8GB) { throw 'Libere 8 GB para o Ubuntu.' }
    $plano = @(Inventario)
    $plano
    $mantidos = foreach ($linha in $plano) {
        if ($linha -match '^Windows\|([^|]+)\|.*\|usar$') { $Matches[1] }
    }
    if ($mantidos) { Write-Host "Vou manter no Windows: $($mantidos -join ', ')." }
    $faltam = foreach ($linha in $plano) {
        if ($linha -match '^[^|]+\|([^|]+)\|.*\|instalar(\||$)') { $Matches[1] }
    }
    if ($faltam) { Write-Host "Vou instalar: $($faltam -join ', ')." }
    $reiniciar = Ajustar-Config
    foreach($f in @('VirtualMachinePlatform','Microsoft-Windows-Subsystem-Linux')){
        if ((Get-WindowsOptionalFeature -Online -FeatureName $f).State -ne 'Enabled') {
            Enable-WindowsOptionalFeature -Online -FeatureName $f -All -NoRestart
            $reiniciar = $true
        }
    }
    if ($reiniciar) {
        if ($Retomar) { throw 'Recursos pendentes. Reinicie e repita a entrada.' }
        $cmd = 'powershell.exe -NoProfile -ExecutionPolicy Bypass -File "' + $PSCommandPath + '" -Retomar'
        if ($cmd.Length -gt 259) { throw 'Use uma pasta mais curta e repita.' }
        Set-ItemProperty 'HKCU:\Software\Microsoft\Windows\CurrentVersion\RunOnce' -Name KitMausBotWSL -Value $cmd
        Read-Host 'Salve seu trabalho e pressione Enter para reiniciar e continuar ao entrar no Windows'
        shutdown.exe /r /t 0
        return
    }
    $aprovadas = @('nenhuma')
    foreach ($linha in $plano) {
        $sistema,$nome,$local,$numero,$acao,$minimo = $linha.Split('|')
        if ($nome -notin 'WSL','node','desktop','openmausbot' -or ($sistema -eq 'Windows' -and $nome -ne 'WSL')) { continue }
        if ($acao -eq 'perguntar') { throw "Nao consegui confirmar a versao de $nome. Mantive a instalacao." }
        if ($acao -eq 'atualizar') {
            $sim = Read-Host "$nome $numero no $sistema fica abaixo do minimo $minimo do kit. Atualizar pelo pacote oficial? Digite SIM para continuar"
            if ($sim -ne 'sim') { throw "Atualizacao de $nome cancelada." }
            $aprovadas += $nome
        }
    }
    if ($plano -match '^Windows\|WSL\|.*\|(instalar|atualizar)\|') {
        $msi = Pacote wsl.msi https://github.com/microsoft/WSL/releases/download/3.0.5/wsl.3.0.5.0.x64.msi 2313efc5873e3f8552f42e77f950fabd913c0289078fa89d2100f3421a525eaa
        $p = Start-Process msiexec.exe -ArgumentList ('/i "'+$msi+'" /qn /norestart') -PassThru -Wait
        if ($p.ExitCode) { throw "Instalador WSL retornou $($p.ExitCode). Reinicie e repita." }
    }
    wsl.exe --version
    if ($LASTEXITCODE) { throw 'Confira a instalacao do WSL.' }
    $existe = Get-ChildItem 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Lxss' -ErrorAction SilentlyContinue |
        Get-ItemProperty | Where-Object DistributionName -eq $distro
    if (!$existe) {
        $imagem = Pacote ubuntu.wsl https://releases.ubuntu.com/24.04.5/ubuntu-24.04.5-wsl-amd64.wsl bb415d824822c4b878125729af451a5d18fb13d1cf5cbed9a7393ad64ac6039e
        wsl.exe --import $distro "$base\Linux" $imagem --version 2
        if ($LASTEXITCODE) { throw 'Falha na importacao do Ubuntu.' }
    } elseif (($existe.BasePath -replace '^\\\\\?\\','') -ne "$base\Linux") {
        throw "Ja existe outro $distro. Preserve a distribuicao e confira o caminho."
    }
    wsl.exe -d $distro -u root --cd $PSScriptRoot --exec bash maquina/preparar.sh maus --wsl ($aprovadas -join ",")
    if ($LASTEXITCODE) { throw 'Falha no Ubuntu. Confira a ultima tarefa e repita instalar.ps1.' }
    Criar-Atalho $inicio $ligar
    Criar-Atalho $app $abrir
    try { & "$PSScriptRoot\energia.ps1" }
    catch { Write-Warning "Confira a energia em Configuracoes. $_" }
    Write-Host 'Abra Abrir MausBot na area de trabalho. Confira a maquina com conferir.ps1 -Maquina.'
}
if ($Assistido) {
    # A conversa precisa voltar antes da janela que pede consentimento.
    if ($Retomar) { throw 'Use somente uma forma de entrada.' }
    # Crie antes da autorização, sem substituir o andamento que a IA já salvou.
    $estado = Join-Path $PSScriptRoot 'receita-estado.json'
    if (!(Test-Path -LiteralPath $estado)) {
        $dados = [ordered]@{
            passo_atual = 'prerequisitos'
            passos_conferidos = @()
            erros = @()
            ia_conectada = $false
            pendencias = @('Confirmar login pela tela do MausBot')
            rotinas = $false
            celular = $false
            retomar = 'Execute conferir.ps1 -Maquina. Se ainda estiver instalando, aguarde sem reiniciar. Preserve perfil.toml.'
        }
        $json = $dados | ConvertTo-Json
        New-Item -Path $estado -ItemType File -Value $json -ErrorAction Stop | Out-Null
    }
    $argsJanela = '-NoProfile -ExecutionPolicy Bypass -File "' + $PSCommandPath + '"'
    Start-Process powershell.exe -ArgumentList $argsJanela -WindowStyle Normal
    Write-Output 'Inicio solicitado. Ainda nao instalado. Peca para clicar Sim no Windows PowerShell e pressionar Enter quando a janela pedir reinicio. Ao voltar, confirmar novamente. Aguarde o fim antes de conferir.'
    return
}
$principal = [Security.Principal.WindowsPrincipal]::new([Security.Principal.WindowsIdentity]::GetCurrent())
# O nome do grupo muda com o idioma do Windows. O SID e sempre o mesmo.
$admin = [Security.Principal.SecurityIdentifier]::new('S-1-5-32-544')
if (!$principal.IsInRole($admin)) {
    # Uma unica tentativa. Sem isto, uma falha aqui abriria janelas sem parar.
    if ($Elevado) {
        Write-Warning 'O Windows nao liberou a permissao de administrador. Nada foi instalado.'
        Read-Host 'Enter para fechar'
        exit 1
    }
    $opcoes = '-NoProfile -ExecutionPolicy Bypass -File "' + $PSCommandPath + '" -Elevado'
    if ($Retomar) { $opcoes += ' -Retomar' }
    $p = Start-Process powershell.exe -Verb RunAs -ArgumentList $opcoes -Wait -PassThru
    exit $p.ExitCode
}
New-Item -ItemType Directory -Path $base -Force | Out-Null
# A trava some com o processo, inclusive se o Windows reiniciar.
$trava = [IO.File]::Open("$base\instalador.lock", 'OpenOrCreate', 'ReadWrite', 'None')
try {
    $erroAberto = "$base\falhou.txt"
    [IO.File]::WriteAllText($erroAberto, '')
    Start-Transcript -Path "$base\instalacao.txt" -Append
    try { Instalar } catch {
        [IO.File]::WriteAllText($erroAberto, 'falhou')
        Write-Warning $_
        Read-Host "Consulte $base\instalacao.txt. Enter para fechar"
        exit 1
    } finally { Stop-Transcript }
} finally { $trava.Dispose() }
