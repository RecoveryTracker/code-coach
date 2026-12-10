# Puts a "Code Coach" shortcut (with the Code Coach icon) on the Desktop and in the Start menu, then opens the Start
# menu folder with the shortcut selected and says to right-click it -> "Pin to taskbar".
# Windows does not let a program pin itself: the only scripted route is the "Start Layout" group policy, which needs
# the Policy Editor (not on Home), re-pins the icon even after you unpin it, and on Windows 10 resets the Start tiles.
# Run once:  powershell -ExecutionPolicy Bypass -File tools\launch\install-shortcut.ps1

$here = $PSScriptRoot
$shell = New-Object -ComObject WScript.Shell
$targets = @(
    [Environment]::GetFolderPath("Desktop"),
    (Join-Path ([Environment]::GetFolderPath("StartMenu")) "Programs")
)
foreach ($dir in $targets) {
    $lnk = $shell.CreateShortcut((Join-Path $dir "Code Coach.lnk"))
    $lnk.TargetPath = Join-Path $env:WINDIR "System32\wscript.exe"
    $lnk.Arguments = "`"" + (Join-Path $here "launch.vbs") + "`""
    $lnk.WorkingDirectory = $here
    $lnk.IconLocation = (Join-Path $here "code-coach.ico") + ",0"
    $lnk.Description = "Start Code Coach (the servers if needed) and open it in its own window"
    $lnk.Save()
    Write-Output "Shortcut: $(Join-Path $dir 'Code Coach.lnk')"
}

# Show the shortcut so pinning it is one right-click away.
$startLnk = Join-Path $targets[1] "Code Coach.lnk"
Start-Process explorer.exe -ArgumentList "/select,`"$startLnk`""
Add-Type -AssemblyName System.Windows.Forms
[System.Windows.Forms.MessageBox]::Show(
    "Code Coach is on your Desktop and in the Start menu.`n`nTo put it on the taskbar: right-click the highlighted " +
    "Code Coach icon -> Pin to taskbar. (On Windows 11 it may be under 'Show more options'.)",
    "Code Coach", "OK", "Information") | Out-Null
