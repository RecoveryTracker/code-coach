# Stops the Code Coach servers the launcher started: whatever is listening on the API port (8765), the UI port
# (5173) and the Web Lab's practice site (8780), with their child processes. Run it with:  powershell -ExecutionPolicy Bypass -File tools\launch\stop.ps1

foreach ($port in 8765, 5173, 8780) {
    $owners = Get-NetTCPConnection -State Listen -LocalPort $port -ErrorAction SilentlyContinue |
        Select-Object -ExpandProperty OwningProcess -Unique
    foreach ($procId in $owners) {
        if ($procId -and $procId -ne 0) {
            & taskkill.exe /PID $procId /T /F | Out-Null
            Write-Output "Stopped the process on port $port (PID $procId)."
        }
    }
}
