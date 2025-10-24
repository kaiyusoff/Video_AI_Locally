@echo off
echo ============================================================
echo     Video AI Analyzer - Service Status Check
echo ============================================================
echo.

echo Checking Backend (Python gRPC Server on port 50051)...
netstat -ano | findstr :50051 >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] Backend is RUNNING on port 50051
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr :50051 ^| findstr LISTENING') do (
        echo     Process ID: %%a
    )
) else (
    echo [!!] Backend is NOT running
)

echo.
echo Checking Frontend (Vite on port 3000)...
netstat -ano | findstr :3000 >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] Frontend dev server is RUNNING on port 3000
) else (
    echo [!!] Frontend dev server is NOT running
)

echo.
echo Checking Tauri Desktop App...
powershell -Command "Get-Process | Where-Object {$_.ProcessName -like '*video-ai*'}" >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] Tauri app is RUNNING
    powershell -Command "Get-Process | Where-Object {$_.ProcessName -like '*video-ai*'} | Select-Object ProcessName, Id | Format-Table -AutoSize"
) else (
    echo [!!] Tauri app is NOT running
)

echo.
echo Checking Ollama Service...
powershell -Command "Invoke-WebRequest -Uri http://localhost:11434/api/tags -UseBasicParsing" >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] Ollama is RUNNING on port 11434
) else (
    echo [!!] Ollama is NOT running
)

echo.
echo ============================================================
echo Summary:
echo ============================================================
echo.
echo If all services are running, you can access:
echo   - Backend API:  localhost:50051 (gRPC)
echo   - Frontend Dev: http://localhost:3000
echo   - Tauri App:    Desktop application window
echo   - Ollama API:   localhost:11434
echo.
pause
