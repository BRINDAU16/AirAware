$ErrorActionPreference = "Stop"
$pidPath = Join-Path $PSScriptRoot "api.pid"
if (-not (Test-Path -LiteralPath $pidPath)) {
    Write-Output "No api.pid file; AirAware API is not recorded as running."
    exit 0
}
$serverProcessId = [int](Get-Content -LiteralPath $pidPath -Raw)
$serverProcess = Get-Process -Id $serverProcessId -ErrorAction SilentlyContinue
if ($serverProcess -and $serverProcess.ProcessName -match "python") {
    Stop-Process -Id $serverProcessId
    Write-Output "Stopped AirAware API (PID $serverProcessId)."
} else {
    Write-Output "The recorded API process is not running."
}
Remove-Item -LiteralPath $pidPath -ErrorAction SilentlyContinue
