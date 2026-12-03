# Puts a "Code Coach" shortcut (with the Code Coach icon) on the Desktop and in the Start menu. Pin it to the taskbar
# by right-clicking it -> "Pin to taskbar" (Windows does not let a program pin itself).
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
