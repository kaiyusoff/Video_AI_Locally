# Start Backend - Python gRPC Server
# This script activates the virtual environment and starts the backend server

Write-Host "Starting Video AI Analyzer Backend..." -ForegroundColor Cyan

# Navigate to backend directory
Set-Location -Path $PSScriptRoot

# Activate virtual environment
Write-Host "Activating Python virtual environment..." -ForegroundColor Yellow
$venvPath = "C:\Video_AI_Locally\.venv\Scripts\Activate.ps1"

if (Test-Path $venvPath) {
    & $venvPath
} else {
    Write-Host "ERROR: Virtual environment not found at $venvPath" -ForegroundColor Red
    Write-Host "Please run setup.ps1 first" -ForegroundColor Red
    exit 1
}

# Check if Ollama models are installed
Write-Host "`nChecking Ollama setup..." -ForegroundColor Cyan
python test_ollama.py

Write-Host "`n" + ("=" * 60) -ForegroundColor Green
Write-Host "Starting gRPC Server on port 50051..." -ForegroundColor Green
Write-Host ("=" * 60) -ForegroundColor Green
Write-Host "`nPress Ctrl+C to stop the server`n" -ForegroundColor Yellow

# Start the backend
python main.py
