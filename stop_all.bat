@echo off
echo ============================================================
echo     Video AI Analyzer - Stopping All Services
echo ============================================================
echo.

echo [1/3] Stopping Tauri Desktop App...
powershell -Command "Get-Process | Where-Object {$_.ProcessName -like '*video-ai*'} | Stop-Process -Force -ErrorAction SilentlyContinue"
echo Done.

echo [2/3] Stopping Backend (Python gRPC Server)...
powershell -Command "$port = Get-NetTCPConnection -LocalPort 50051 -ErrorAction SilentlyContinue; if ($port) { Stop-Process -Id $port.OwningProcess -Force -ErrorAction SilentlyContinue }"
echo Done.

echo [3/3] Stopping Frontend (Vite Dev Server)...
powershell -Command "$port = Get-NetTCPConnection -LocalPort 3000 -ErrorAction SilentlyContinue; if ($port) { Stop-Process -Id $port.OwningProcess -Force -ErrorAction SilentlyContinue }"
echo Done.

echo.
echo ============================================================
echo All services stopped!
echo ============================================================
echo.
echo Note: Ollama service is left running (it's a system service).
echo.
pause
