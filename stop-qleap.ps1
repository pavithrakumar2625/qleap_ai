$ErrorActionPreference = "SilentlyContinue"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$statusFile = Join-Path $root "qleap-status.json"
$ports = 9010, 4300, 4301, 4302, 8000, 4173, 5173

foreach ($port in $ports) {
  $lines = netstat -ano | Select-String ":$port"
  foreach ($line in $lines) {
    $parts = ($line -split "\s+") | Where-Object { $_ }
    if ($parts.Length -lt 5) { continue }
    $targetPid = $parts[-1]
    if ($targetPid -match "^\d+$" -and $targetPid -ne "0") {
      taskkill /PID $targetPid /F | Out-Null
    }
  }
}

Remove-Item $statusFile -ErrorAction SilentlyContinue
