# Start Both Backend and Frontend
# This script runs both services in background windows

Write-Host "========================================================" -ForegroundColor Cyan
Write-Host "     Video AI Analyzer - Starting All Services         " -ForegroundColor Cyan
Write-Host "========================================================" -ForegroundColor Cyan

Write-Host ""
Write-Host "[1/3] Checking Ollama models..." -ForegroundColor Yellow
& "C:\Video_AI_Locally\.venv\Scripts\python.exe" "C:\Video_AI_Locally\backend\test_ollama.py"

Write-Host ""
Write-Host "[2/3] Starting Backend in new window..." -ForegroundColor Green
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "& 'C:\Video_AI_Locally\backend\start_backend.ps1'"
)

Write-Host "[2/3] Waiting 8 seconds for backend to initialize..." -ForegroundColor Yellow
Start-Sleep -Seconds 8

Write-Host ""
Write-Host "[3/3] Starting Frontend in new window..." -ForegroundColor Green
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "& 'C:\Video_AI_Locally\frontend\start_frontend.ps1'"
)

Write-Host ""
Write-Host "[OK] Both services started in background windows!" -ForegroundColor Green

Write-Host ""
Write-Host "Service Status:" -ForegroundColor Cyan
Write-Host "  Backend:  Running on port 50051 (gRPC)" -ForegroundColor White
Write-Host "  Frontend: Running on port 3000 (Vite) + Tauri Desktop App" -ForegroundColor White

Write-Host ""
Write-Host "The Tauri desktop application should open automatically." -ForegroundColor Yellow

Write-Host ""
Write-Host "To stop the services:" -ForegroundColor Cyan
Write-Host "  - Close the Tauri app window" -ForegroundColor White
Write-Host "  - Press Ctrl+C in each PowerShell window" -ForegroundColor White

Write-Host ""
Write-Host "Logs and Data:" -ForegroundColor Cyan
Write-Host "  Backend logs:    backend\logs\" -ForegroundColor White
Write-Host "  Uploaded videos: backend\uploads\" -ForegroundColor White
Write-Host "  Generated docs:  backend\outputs\" -ForegroundColor White

Write-Host ""
Write-Host "Press any key to exit this window..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey('NoEcho,IncludeKeyDown')
