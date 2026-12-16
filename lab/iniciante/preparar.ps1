$ErrorActionPreference = 'Stop'
$delta = [DateTime]::UtcNow - (Get-Date)
tzutil /s UTC
if ([math]::Abs($delta.TotalHours - 8) -lt 0.1) { Set-Date -Adjust (-$delta) }
Copy-Item "$PSScriptRoot\kit.zip" "$env:USERPROFILE\Downloads\kit.zip"
$acao = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File $PSScriptRoot\canal.ps1"
$usuario = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName CanalLab -Action $acao -Principal $usuario -Trigger (New-ScheduledTaskTrigger -AtLogOn)
Start-ScheduledTask CanalLab
Get-Date
