@echo off
echo ============================================================
echo     Video AI Analyzer - Starting All Services
echo ============================================================
echo.

echo [0/2] Cleaning up any previous instances...
powershell -Command "Get-Process | Where-Object {$_.ProcessName -eq 'python' -and $_.MainWindowTitle -like '*Backend*'} | Stop-Process -Force -ErrorAction SilentlyContinue"
powershell -Command "$port = Get-NetTCPConnection -LocalPort 50051 -ErrorAction SilentlyContinue; if ($port) { Stop-Process -Id $port.OwningProcess -Force -ErrorAction SilentlyContinue }"
timeout /t 2 /nobreak >nul

echo [1/2] Starting Backend (Python gRPC Server)...
start "Backend - Video AI Analyzer" powershell -NoExit -Command "cd C:\Video_AI_Locally\backend; $env:Path = 'C:\Video_AI_Locally\.venv\Scripts;' + $env:Path; python main.py"

echo [1/2] Waiting for backend to initialize...
timeout /t 5 /nobreak >nul

echo [2/2] Starting Frontend (Tauri Desktop App)...
start "Frontend - Video AI Analyzer" powershell -NoExit -Command "cd C:\Video_AI_Locally\frontend; $env:Path = 'C:\Program Files\nodejs;' + $env:USERPROFILE + '\.cargo\bin;' + $env:Path; npm run tauri:dev"

echo.
echo ============================================================
echo     All services started!
echo ============================================================
echo.
echo Backend:  Running on port 50051 (gRPC Server)
echo Frontend: Building and will launch Tauri Desktop App
echo.
echo Two PowerShell windows should have opened:
echo   1. Backend window (Python server)
echo   2. Frontend window (Tauri build)
echo.
echo The desktop application will open automatically.
echo.
echo To stop: Close the Tauri app and press Ctrl+C in both windows.
echo.
pause
