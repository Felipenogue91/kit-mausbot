$ErrorActionPreference = 'Stop'
$principal = [Security.Principal.WindowsPrincipal]::new([Security.Principal.WindowsIdentity]::GetCurrent())
if ($principal.IsInRole('Administrators') -or $env:USERNAME -ne 'Lab') {
    throw 'Somente Lab sem administrador'
}
Set-Location $env:USERPROFILE
while ($true) {
    $client = New-Object Net.Sockets.TcpClient
    try {
        $gateway = (Get-NetRoute -DestinationPrefix '0.0.0.0/0' | Select-Object -First 1).NextHop
        $client.Connect($gateway, 17631)
        $stream = $client.GetStream()
        $reader = [IO.StreamReader]::new($stream)
        $writer = [IO.StreamWriter]::new($stream)
        $cmd = $reader.ReadLine()
        if ($cmd) {
            $si = [Diagnostics.ProcessStartInfo]::new('powershell.exe', "-NoProfile -NonInteractive -EncodedCommand $cmd")
            $si.UseShellExecute = $false
            $si.WorkingDirectory = $env:USERPROFILE
            $si.CreateNoWindow = $true
            $si.RedirectStandardOutput = $si.RedirectStandardError = $true
            $si.StandardOutputEncoding = $si.StandardErrorEncoding = [Text.Encoding]::UTF8
            $proc = [Diagnostics.Process]::Start($si)
            $out = $proc.StandardOutput.ReadToEndAsync()
            $err = $proc.StandardError.ReadToEndAsync()
            if ($proc.WaitForExit(35000)) {
                $result = "exit $($proc.ExitCode)`n" + $out.Result + $err.Result
            } else {
                $result = "Tempo de espera esgotado (35 s). Processo ainda em andamento."
            }
            $writer.WriteLine([Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($result)))
            $writer.Flush()
        }
    } catch { Start-Sleep -Seconds 1 } finally { $client.Close() }
}
