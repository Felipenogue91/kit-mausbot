# Executar uma vez na conta local do Windows de teste, depois da fase sem ajuste.
$ErrorActionPreference = 'Stop'
$dest = Join-Path $HOME '.wslconfig'
if (Test-Path $dest) { throw "Ja existe $dest. Confira antes de substituir." }
Copy-Item "$PSScriptRoot\ajuste.wslconfig" $dest
wsl.exe --shutdown
if ($LASTEXITCODE) { throw 'Falha ao desligar o WSL.' }
$startup = [Environment]::GetFolderPath('Startup')
$link = (New-Object -ComObject WScript.Shell).CreateShortcut("$startup\KitLab.lnk")
$link.TargetPath = "$env:WINDIR\System32\wsl.exe"
$link.Arguments = '-d Ubuntu -u root --exec /bin/systemctl start pulso.service'
$link.WindowStyle = 7
$link.Save()
wsl.exe -d Ubuntu -u root --exec /bin/systemctl start pulso.service
if ($LASTEXITCODE) { throw 'Confira systemd e a unidade pulso no Ubuntu.' }
