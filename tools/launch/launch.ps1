# Code Coach launcher: what the taskbar / desktop shortcut runs (through launch.vbs, so no console window flashes).
#
# 1. Starts the API (127.0.0.1:8765) and the UI (Vite, :5173) - each only if it is not already listening - as
#    HIDDEN background processes that are not tied to any terminal, so they keep running until you log off or
#    stop them (stop.ps1). Logs go to logs\api.log and logs\ui.log, the previous run kept as *.prev, as start.bat does.
# 2. Waits until the UI answers (up to ~60 s).
# 3. Opens Code Coach in its own app window (Chrome's --app mode: no tabs, no address bar); Edge if there is no
#    Chrome, the default browser as a last resort.
#
# Everything is relative to this file, so it works from any clone of the repo.

$ErrorActionPreference = "Stop"
$root = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$logs = Join-Path $root "logs"
if (-not (Test-Path $logs)) { New-Item -ItemType Directory -Path $logs | Out-Null }
$url = "http://localhost:5173"
# The launcher runs with no window, so what it did (and any error) goes to logs\launcher.log.
Start-Transcript -Path (Join-Path $logs "launcher.log") -Force | Out-Null
trap { Write-Output "LAUNCHER ERROR: $_"; Stop-Transcript | Out-Null; break }

function Test-Listening([int]$port) {
    try {
        return [bool](Get-NetTCPConnection -State Listen -LocalPort $port -ErrorAction Stop)
    } catch {
        return $false
    }
}

function Move-Log([string]$name) {
    $log = Join-Path $logs $name
    if (Test-Path $log) { Move-Item -Force $log "$log.prev" -ErrorAction SilentlyContinue }
}

$env:PYTHONUNBUFFERED = "1"
$env:NO_COLOR = "1"

if (-not (Test-Listening 8765)) {
    Move-Log "api.log"
    $python = Join-Path $root ".venv\Scripts\python.exe"
    Start-Process -FilePath "cmd.exe" -WorkingDirectory $root -WindowStyle Hidden `
        -ArgumentList "/c", "`"$python`" tools\serve_api.py > logs\api.log 2>&1"
}

if (-not (Test-Listening 5173)) {
    Move-Log "ui.log"
    Start-Process -FilePath "cmd.exe" -WorkingDirectory (Join-Path $root "web") -WindowStyle Hidden `
        -ArgumentList "/c", "npm run dev > ..\logs\ui.log 2>&1"
}

# Wait for the UI to be listening before opening the window (a blank "can't connect" page is no way to start).
# A port check, not an HTTP request: Windows PowerShell's Invoke-WebRequest to localhost can hang on the system
# proxy settings, which once made this wait three minutes for a UI that was already up.
$waited = 0
while (-not (Test-Listening 5173) -and $waited -lt 60) {
    Start-Sleep -Seconds 1
    $waited++
}
if ($waited -gt 0) { Start-Sleep -Seconds 2 }  # Vite's first page build
Write-Output "UI listening after ${waited}s"

$chrome = @(
    "$env:ProgramFiles\Google\Chrome\Application\chrome.exe",
    "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
    "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe"
) | Where-Object { Test-Path $_ } | Select-Object -First 1
$edge = @(
    "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe",
    "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe"
) | Where-Object { Test-Path $_ } | Select-Object -First 1

if ($chrome) {
    Write-Output "Opening $url in a Chrome app window ($chrome)"
    Start-Process -FilePath $chrome -ArgumentList "--app=$url"
} elseif ($edge) {
    Write-Output "Opening $url in an Edge app window ($edge)"
    Start-Process -FilePath $edge -ArgumentList "--app=$url"
} else {
    Write-Output "Opening $url in the default browser"
    Start-Process $url
}
Stop-Transcript | Out-Null
