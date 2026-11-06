# Stop the GrainCore API server (the python process running from this .venv).
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$venvPython = Join-Path $root ".venv\Scripts\python.exe"

$targets = Get-Process python -ErrorAction SilentlyContinue |
    Where-Object { $_.Path -eq $venvPython }

if ($targets) {
    $ids = ($targets | Select-Object -ExpandProperty Id) -join ', '
    $targets | Stop-Process -Force
    Write-Host "Stopped: $ids"
} else {
    Write-Host "No server process found (port 8000 may be free)."
}
