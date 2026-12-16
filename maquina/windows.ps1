$ErrorActionPreference = 'Stop'
$env:WSL_UTF8 = '1'
$distro = 'Ubuntu-MausBot'
$base = "$env:LOCALAPPDATA\KitMausBotWSL"
$cfg = "$HOME\.wslconfig"
$inicio = [Environment]::GetFolderPath('Startup') + '\Iniciar Ubuntu MausBot.lnk'
$app = [Environment]::GetFolderPath('DesktopDirectory') + '\Abrir MausBot.lnk'
$alvos = @{ general='instanceIdleTimeout'; wsl2='vmIdleTimeout' }

function Ajustar-Config {
    $existe = Test-Path -LiteralPath $cfg
    $texto = ''
    if ($existe) {
        $texto = [IO.File]::ReadAllText($cfg)
        if ($texto.Contains([char]0xfffd)) { throw 'Confira a codificacao de .wslconfig.' }
    }
    $linhas = [Collections.Generic.List[string]]::new()
    if ($texto) { $linhas.AddRange([string[]]($texto -split '\r?\n')) }
    $mudou = $false
    foreach ($secao in $alvos.Keys) {
        $chave = $alvos[$secao]
        $pos = -1
        $ativa = $false
        $achou = $false
        for ($i=0; $i -lt $linhas.Count; $i++) {
            if ($linhas[$i] -match '^\s*\[([^\]]+)\]') {
                $ativa = $Matches[1].Trim() -eq $secao
                if ($ativa) { $pos = $i + 1 }
            } elseif ($ativa -and $linhas[$i] -match "^\s*$chave\s*=") {
                $achou = $true
                if ($linhas[$i] -notmatch "^\s*$chave\s*=\s*-1\s*([#;].*)?$") {
                    $linhas[$i] = $linhas[$i] -replace '(=\s*)[^#;]*','$1-1 '
                    $mudou = $true
                }
            }
        }
        if (!$achou) {
            if ($pos -lt 0) { $linhas.Add("[$secao]"); $pos = $linhas.Count }
            $linhas.Insert($pos,"$chave=-1")
            $mudou = $true
        }
    }
    if ($mudou) {
        if ($existe) {
            $copia = "$cfg.antes-kit-$([DateTime]::Now.Ticks)"
            Copy-Item -LiteralPath $cfg -Destination $copia
            Write-Warning "Guardei o anterior em $copia"
        }
        [IO.File]::WriteAllText($cfg,($linhas -join [Environment]::NewLine))
    }
    return $mudou
}

function Criar-Atalho($arquivo,$parametros) {
    $link = (New-Object -ComObject WScript.Shell).CreateShortcut($arquivo)
    $exe = $destinoAtalho
    if (Test-Path -LiteralPath $arquivo) {
        if ($link.TargetPath -eq $exe -and $link.Arguments -eq $parametros) { return }
        $copia = "$base\$([IO.Path]::GetFileName($arquivo)).antes-kit-$([DateTime]::Now.Ticks)"
        Copy-Item -LiteralPath $arquivo -Destination $copia
        Write-Warning "Atalho alterado guardado em $copia"
    }
    $link.TargetPath = $exe
    $link.Arguments = $parametros
    if ($arquivo -eq $app) {
        $link.IconLocation = if ($exe -eq "$env:WINDIR\System32\wsl.exe") { "$exe,0" } else {
            "$env:LOCALAPPDATA\Programs\openmausbot\OpenMausBot.exe,0"
        }
    }
    $link.WindowStyle = 7
    $link.Save()
}
function Atualizar-Destino {
    $script:destinoAtalho = "$env:WINDIR\System32\wsl.exe"
    $script:abrir = "-d $distro -u maus --cd ~ --exec /usr/local/bin/abrir-mausbot"
    if (Test-Path -LiteralPath "$base\ponte-ativa.txt") {
        $script:destinoAtalho = "$env:WINDIR\System32\WindowsPowerShell\v1.0\powershell.exe"
        $script:abrir = '-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File "' + $base + '\ponte\ponte.ps1" Abrir'
    }
    $script:ligar = $abrir
}
Atualizar-Destino
