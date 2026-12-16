function Plano-WSL {
    $exe = "$env:ProgramFiles\WSL\wsl.exe"
    $store = Get-AppxPackage -Name MicrosoftCorporationII.WindowsSubsystemForLinux | Select-Object -First 1
    if (!(Test-Path -LiteralPath $exe) -and !$store) {
        return 'WSL|-|-|instalar|3.0.5'
    }
    $v = (wsl.exe --version | Out-String) -replace "\x00",""
    if ($store -and !(Test-Path $exe)) { $exe = $store.InstallLocation }
    if ($LASTEXITCODE -or $v -notmatch '(\d+\.\d+\.\d+(?:\.\d+)?)') {
        return "WSL|$exe|-|perguntar|3.0.5"
    }
    $numero = $Matches[1]
    $acao = if ([version]$numero -lt [version]'3.0.5') { 'atualizar' } else { 'usar' }
    "WSL|$exe|$numero|$acao|3.0.5"
}

function Inventario {
    $programas = Get-ItemProperty 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*',
        'HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*',
        'HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*' -ErrorAction SilentlyContinue
    foreach ($nome in 'node','npm','python','git','warp','claude','codex','agy','openmausbot','ai-memory') {
        $comando = Get-Command $nome -CommandType Application -ErrorAction SilentlyContinue |
            Where-Object { $_.Source -notlike '*\Microsoft\WindowsApps\python*.exe' } | Select-Object -First 1
        $padrao = switch ($nome) {
            'node' { '^Node\.js\b' }
            'python' { '^Python 3\.[\d.]+ \(64-bit\)$' }
            default { '^' + [regex]::Escape($nome) + '( |$)' }
        }
        $registro = $programas | Where-Object DisplayName -Match $padrao | Select-Object -First 1
        $local = $comando.Source
        $v = $comando.FileVersionInfo.ProductVersion
        if (!$v -and $nome -eq 'npm' -and $local) {
            $manifesto = Join-Path (Split-Path $local) 'node_modules\npm\package.json'
            if (Test-Path -LiteralPath $manifesto) {
                try { $v = (Get-Content -LiteralPath $manifesto -Raw | ConvertFrom-Json).version }
                catch { $v = $null }
            }
        }
        if (!$v) { $v = $registro.DisplayVersion }
        if (!$local) { $local = $registro.InstallLocation }
        if (!$local) { $local = $registro.DisplayIcon }
        if (!$local) { $local = $registro.PSPath }
        if (!$v) { $v = 'desconhecida' }
        if ($local) { "Windows|$nome|$local|$v|usar" }
        else { "Windows|$nome|-|-|perguntar" }
    }
    $wsl = Plano-WSL
    "Windows|$wsl"
    $existente = Get-ChildItem 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Lxss' -ErrorAction SilentlyContinue |
        Get-ItemProperty | Where-Object DistributionName -eq $distro
    if (!$existente) {
        "Windows|$distro|-|-|instalar"
        foreach ($nome in 'node','npm','git','python3','ansible-playbook','openmausbot','desktop') { "Ubuntu|$nome|-|-|instalar" }
        foreach ($nome in 'warp-terminal','claude','codex','agy','ai-memory') { "Ubuntu|$nome|-|-|perguntar" }
        return
    }
    if (($existente.BasePath -replace '^\\\\\?\\','') -ne "$base\Linux" -or $existente.Version -ne 2) {
        throw "Outro $distro encontrado. Confira a origem antes de continuar."
    }
    $sistema = wsl.exe -d $distro -u root --exec cat /etc/os-release
    if ($LASTEXITCODE -or $sistema -notcontains 'ID=ubuntu' -or $sistema -notcontains 'VERSION_ID="24.04"') {
        throw "Confira a distribuicao. O kit precisa de Ubuntu 24.04."
    }
    "Windows|$distro|$base\Linux|24.04 WSL2|usar"
    $linhas = @(wsl.exe -d $distro -u root --cd "$PSScriptRoot" --exec bash versoes.sh)
    if ($LASTEXITCODE -or $linhas.Count -ne 3) { throw 'Falhou a leitura das versoes no Ubuntu.' }
    foreach ($linha in $linhas) { "Ubuntu|$linha" }
    $usuario = 'maus'
    wsl.exe -d $distro -u root --exec getent passwd maus | Out-Null
    if ($LASTEXITCODE) { $usuario = 'root' }
    wsl.exe -d $distro -u $usuario --cd "$PSScriptRoot" --exec bash opcionais.sh |
        ForEach-Object { "Ubuntu|$_" }
    if ($LASTEXITCODE) { throw 'Confira os programas do Ubuntu.' }
}
