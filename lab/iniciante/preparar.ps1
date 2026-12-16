$ErrorActionPreference = 'Stop'
$politica = 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System'
Set-ItemProperty $politica EnableLUA 1
tzutil /s UTC
# Depois de reiniciar, conferir UTC pelo canal antes de ajustar a hora.
Copy-Item "$PSScriptRoot\kit.zip" "$env:USERPROFILE\Downloads\kit.zip"
$acao = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File $PSScriptRoot\canal.ps1"
$usuario = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName CanalLab -Action $acao -Principal $usuario -Trigger (New-ScheduledTaskTrigger -AtLogOn)
Write-Host 'Reinicie o Windows antes de usar o canal.'
