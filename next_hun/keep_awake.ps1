# Keeps Windows from sleeping until the given time (default 07:15), then lets go.
param([string]$Until = "07:15")
Add-Type -Namespace W -Name P -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
$end = [datetime]::ParseExact($Until, "HH:mm", $null); if ($end -lt (Get-Date)) { $end = $end.AddDays(1) }
while ((Get-Date) -lt $end) { [W.P]::SetThreadExecutionState(0x80000001) | Out-Null; Start-Sleep -Seconds 60 }
[W.P]::SetThreadExecutionState(0x80000000) | Out-Null
