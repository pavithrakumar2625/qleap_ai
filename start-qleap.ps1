$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$statusFile = Join-Path $root "qleap-status.json"
$services = @(
  @{
    Name = "API"
    Port = 9010
    Url = "http://127.0.0.1:9010/api/health"
    WorkingDirectory = Join-Path $root "apps\api"
    Script = "Set-Location '$($root -replace '\\','\\')\apps\api'; python -m uvicorn src.main:app --host 127.0.0.1 --port 9010"
    OutLog = Join-Path $root "qleap-api.out.log"
    ErrLog = Join-Path $root "qleap-api.err.log"
  }
)

function Stop-PortProcesses {
  param([int[]]$Ports)
  foreach ($port in $Ports) {
    $lines = netstat -ano | Select-String ":$port"
    foreach ($line in $lines) {
      $parts = ($line -split "\s+") | Where-Object { $_ }
      if ($parts.Length -lt 5) { continue }
      $targetPid = $parts[-1]
      if ($targetPid -match "^\d+$" -and $targetPid -ne "0") {
        taskkill /PID $targetPid /F | Out-Null
        Start-Sleep -Milliseconds 200
      }
    }
  }
}

function Wait-ForUrl {
  param([string]$Name, [string]$Url, [int]$TimeoutSeconds = 30)
  $deadline = (Get-Date).AddSeconds($TimeoutSeconds)
  do {
    try {
      $response = Invoke-WebRequest -UseBasicParsing $Url -TimeoutSec 3
      if ($response.StatusCode -ge 200 -and $response.StatusCode -lt 500) { return }
    } catch {
      Start-Sleep -Milliseconds 500
    }
  } while ((Get-Date) -lt $deadline)
  throw "$Name did not become ready at $Url."
}

Stop-PortProcesses -Ports ($services | ForEach-Object { $_.Port })
Remove-Item ($services | ForEach-Object { $_.OutLog; $_.ErrLog }) -ErrorAction SilentlyContinue
Remove-Item $statusFile -ErrorAction SilentlyContinue

$started = @()
foreach ($service in $services) {
  foreach ($path in @(
    (Join-Path $root "apps\web-app\dist\index.html"),
    (Join-Path $root "apps\portal\dist\index.html"),
    (Join-Path $root "apps\widget\dist\index.html")
  )) {
    if (-not (Test-Path $path)) {
      throw "Build output is missing at $path. Run the frontend builds first."
    }
  }
  $process = Start-Process powershell `
    -ArgumentList @("-NoProfile", "-Command", $service.Script) `
    -RedirectStandardOutput $service.OutLog `
    -RedirectStandardError $service.ErrLog `
    -PassThru
  $started += [pscustomobject]@{
    name = $service.Name
    pid = $process.Id
    port = $service.Port
    url = $service.Url
  }
}

foreach ($service in $services) {
  Wait-ForUrl -Name $service.Name -Url $service.Url
}

$started | ConvertTo-Json | Set-Content -Encoding utf8 $statusFile
Write-Host "QLEAP is ready."
Write-Host "Main App: http://127.0.0.1:9010/"
Write-Host "Portal:   http://127.0.0.1:9010/portal/"
Write-Host "Widget:   http://127.0.0.1:9010/widget/"
Write-Host "API:      http://127.0.0.1:9010/api/health"
