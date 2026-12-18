param(
    [int]$Port = 8000,
    [string]$ApiKey = ""
)

$ErrorActionPreference = "Stop"
$serverPath = Join-Path $PSScriptRoot "airaware_api.py"
$python = (Get-Command python -ErrorAction Stop).Source
if (-not $ApiKey) {
    $ApiKey = [guid]::NewGuid().ToString("N")
}
$env:AIRAWARE_API_KEY = $ApiKey
$stdoutPath = Join-Path $PSScriptRoot "api_stdout.log"
$stderrPath = Join-Path $PSScriptRoot "api_stderr.log"
$process = Start-Process -FilePath $python `
-ArgumentList ('-u "{0}" --host 0.0.0.0 --port {1}' -f $serverPath, $Port) `    -WorkingDirectory $PSScriptRoot `
    -WindowStyle Hidden `
    -PassThru `
    -RedirectStandardOutput $stdoutPath `
    -RedirectStandardError $stderrPath
$process.Id | Set-Content -LiteralPath (Join-Path $PSScriptRoot "api.pid")
Write-Output "Started AirAware API (PID $($process.Id)) on port $Port."
Write-Output "API key (save and share securely with your teammate): $ApiKey"
Write-Output "Health check: http://127.0.0.1:$Port/health"
Write-Output "POST endpoint: http://127.0.0.1:$Port/predict"
