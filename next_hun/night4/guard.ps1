# Runs one hun.exe job with a memory guard (night 4, after the 03:20 crash of night 3 ran the laptop out of RAM).
# Polls every second: records the peak working set, and kills the job if free physical memory drops below -MinFreeGB.
# Prints one line: exit code, seconds, peak GB, lowest free GB, and "KILLED" if the guard stopped it.
param(
    [Parameter(Mandatory)] [string] $Exe,
    [Parameter(Mandatory)] [string] $ArgLine,
    [double] $MinFreeGB = 6,
    [string] $ErrFile = "",
    [string] $StopAt = ""   # "HH:mm": kill the job at this time of day
)
$deadline = if ($StopAt) { [datetime]::ParseExact($StopAt, "HH:mm", $null) } else { [datetime]::MaxValue }
$psi = New-Object System.Diagnostics.ProcessStartInfo
$psi.FileName = $Exe
$psi.Arguments = $ArgLine
$psi.UseShellExecute = $false
$psi.RedirectStandardError = $true
$psi.RedirectStandardOutput = $true
$psi.CreateNoWindow = $true
$p = [System.Diagnostics.Process]::Start($psi)
$errTask = $p.StandardError.ReadToEndAsync()
$outTask = $p.StandardOutput.ReadToEndAsync()
$t0 = Get-Date
$peak = 0.0; $minFree = 1e9; $killed = $false
while (-not $p.HasExited) {
    try { $p.Refresh(); $ws = $p.WorkingSet64 / 1GB; if ($ws -gt $peak) { $peak = $ws } } catch {}
    $free = (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB
    if ($free -lt $minFree) { $minFree = $free }
    if ($free -lt $MinFreeGB) { try { $p.Kill() } catch {}; $killed = "free memory below $MinFreeGB GB"; break }
    if ((Get-Date) -gt $deadline) { try { $p.Kill() } catch {}; $killed = "past $StopAt"; break }
    Start-Sleep -Milliseconds 1000
}
$p.WaitForExit()
$err = $errTask.Result
if ($ErrFile) { Add-Content -Path $ErrFile -Value $err -Encoding utf8 }
$code = if ($killed) { -1 } else { $p.ExitCode }
$secs = ((Get-Date) - $t0).TotalSeconds
"rc={0} secs={1:N0} peak_GB={2:N2} min_free_GB={3:N1}{4}" -f $code, $secs, $peak, $minFree, $(if ($killed) { " KILLED ($killed)" } else { "" })
