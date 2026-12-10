# Code Coach launcher: what the taskbar / desktop shortcut runs (through launch.vbs, so no console window flashes).
#
# 0. Updates from GitHub: fetches origin/main and fast-forwards to it (only on a clean main with no unpushed
#    commits; skipped when offline or git is missing). New requirements / package.json get installed, running
#    servers are restarted (stop.ps1) so the new code takes effect, and a tray notification says how many changes
#    came in. Practice progress (.data\) is gitignored, so an update never touches it.
#    Set CODE_COACH_SKIP_UPDATE=1 to launch without checking.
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

# Runs git in the repo and returns its exit code. Output is discarded; EAP is relaxed because Windows PowerShell
# turns a native command's stderr into terminating errors under "Stop".
function Invoke-Git([string[]]$gitArgs) {
    $ErrorActionPreference = "Continue"
    & git -C $root @gitArgs 2>&1 | Out-Null
    return $LASTEXITCODE
}
function Get-GitOutput([string[]]$gitArgs) {
    $ErrorActionPreference = "Continue"
    $out = & git -C $root @gitArgs 2>$null
    return (@($out) -join "`n").Trim()
}

# Pull new commits from GitHub. Returns the number of new commits (0 = nothing changed).
function Update-FromGitHub {
    if (-not (Get-Command git -ErrorAction SilentlyContinue)) { Write-Host "update: git not found - skipped"; return 0 }
    $branch = Get-GitOutput @("symbolic-ref", "--short", "-q", "HEAD")
    if ($branch -ne "main") { Write-Host "update: on '$branch', not main - skipped"; return 0 }
    if ((Invoke-Git @("diff", "--quiet")) -ne 0 -or (Invoke-Git @("diff", "--cached", "--quiet")) -ne 0) {
        Write-Host "update: tracked files have local edits - skipped"; return 0
    }
    # Fetch in its own process with a 20 s limit, so a dead network can't hang the launch.
    $fetch = Start-Process -FilePath "git" -ArgumentList "-C", "`"$root`"", "fetch", "-q", "origin", "main" `
        -WindowStyle Hidden -PassThru
    $null = $fetch.Handle  # without touching the handle now, ExitCode comes back empty after the process exits
    if (-not $fetch.WaitForExit(20000)) {
        try { $fetch.Kill() } catch {}
        Write-Host "update: fetch timed out (offline?) - skipped"; return 0
    }
    if ($fetch.ExitCode -ne 0) { Write-Host "update: fetch failed (offline?) - skipped"; return 0 }
    $old = Get-GitOutput @("rev-parse", "HEAD")
    $new = Get-GitOutput @("rev-parse", "origin/main")
    if ($old -eq $new) { Write-Host "update: up to date ($($old.Substring(0, 7)))"; return 0 }
    if ((Invoke-Git @("merge-base", "--is-ancestor", "HEAD", "origin/main")) -ne 0) {
        Write-Host "update: this clone has commits GitHub doesn't - skipped"; return 0
    }
    if ((Invoke-Git @("merge", "-q", "--ff-only", "origin/main")) -ne 0) {
        Write-Host "update: fast-forward failed - skipped"; return 0
    }
    $count = [int](Get-GitOutput @("rev-list", "--count", "$old..$new"))
    Write-Host "update: $($old.Substring(0, 7)) -> $($new.Substring(0, 7)) ($count commits)"
    $changed = (Get-GitOutput @("diff", "--name-only", $old, $new)) -split "`n"
    $python = Join-Path $root ".venv\Scripts\python.exe"
    if (($changed -match '^(requirements\.txt|pyproject\.toml)$') -and (Test-Path $python)) {
        Write-Host "update: Python packages changed - installing"
        $ErrorActionPreference = "Continue"
        & $python -m pip install -q -r (Join-Path $root "requirements.txt") 2>&1 | Out-Null
    }
    if (($changed -match '^web/package(-lock)?\.json$') -and (Test-Path (Join-Path $root "web\node_modules"))) {
        Write-Host "update: web packages changed - installing"
        Start-Process -FilePath "cmd.exe" -WorkingDirectory (Join-Path $root "web") -WindowStyle Hidden -Wait `
            -ArgumentList "/c", "npm install --no-audit --no-fund > ..\logs\npm-install.log 2>&1"
    }
    return $count
}

$updates = 0
if (-not $env:CODE_COACH_SKIP_UPDATE) {
    try { $updates = Update-FromGitHub } catch { Write-Output "update: error - $_ - skipped"; $updates = 0 }
    $updates = [int]($updates | Select-Object -Last 1)
}

# New code while the servers are up: restart them so it takes effect.
if ($updates -gt 0 -and ((Test-Listening 8765) -or (Test-Listening 5173))) {
    Write-Output "restarting servers for the update"
    & (Join-Path $PSScriptRoot "stop.ps1")
    $w = 0
    while (((Test-Listening 8765) -or (Test-Listening 5173)) -and $w -lt 20) { Start-Sleep -Milliseconds 500; $w++ }
}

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

if ($updates -gt 0) {
    # A tray balloon (Windows shows it as a notification). Kept alive briefly, then cleaned up.
    try {
        Add-Type -AssemblyName System.Windows.Forms, System.Drawing
        $tray = New-Object System.Windows.Forms.NotifyIcon
        $ico = Join-Path $PSScriptRoot "code-coach.ico"
        $tray.Icon = if (Test-Path $ico) { New-Object System.Drawing.Icon $ico } else { [System.Drawing.SystemIcons]::Information }
        $tray.Visible = $true
        $plural = if ($updates -eq 1) { "" } else { "s" }
        $tray.ShowBalloonTip(5000, "Code Coach", "Updated to the latest version ($updates new change$plural).", "Info")
        Start-Sleep -Seconds 6
        $tray.Dispose()
    } catch { Write-Output "notification failed: $_" }
}
Stop-Transcript | Out-Null
