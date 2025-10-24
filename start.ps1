# Video AI Analyzer - Master Startup Script
# This script helps you start both backend and frontend

$ErrorActionPreference = "Stop"

Write-Host @"
╔════════════════════════════════════════════════════════════╗
║        Video AI Analyzer - Startup Helper                 ║
╚════════════════════════════════════════════════════════════╝
"@ -ForegroundColor Cyan

Write-Host "`nWhat would you like to start?`n" -ForegroundColor Yellow
Write-Host "  [1] Backend only (Python gRPC Server)" -ForegroundColor White
Write-Host "  [2] Frontend only (Tauri Desktop App)" -ForegroundColor White
Write-Host "  [3] Both (Backend + Frontend in new window)" -ForegroundColor Green
Write-Host "  [4] Test Ollama connection" -ForegroundColor White
Write-Host "  [Q] Quit`n" -ForegroundColor White

$choice = Read-Host "Enter your choice"

switch ($choice) {
    "1" {
        Write-Host "`nStarting Backend..." -ForegroundColor Green
        & "$PSScriptRoot\backend\start_backend.ps1"
    }
    "2" {
        Write-Host "`nStarting Frontend..." -ForegroundColor Green
        Write-Host "Make sure the backend is already running!`n" -ForegroundColor Yellow
        & "$PSScriptRoot\frontend\start_frontend.ps1"
    }
    "3" {
        Write-Host "`nStarting Backend in new window..." -ForegroundColor Green
        Start-Process powershell -ArgumentList "-NoExit", "-File", "$PSScriptRoot\backend\start_backend.ps1"
        
        Write-Host "Waiting 5 seconds for backend to start..." -ForegroundColor Yellow
        Start-Sleep -Seconds 5
        
        Write-Host "`nStarting Frontend..." -ForegroundColor Green
        & "$PSScriptRoot\frontend\start_frontend.ps1"
    }
    "4" {
        Write-Host "`nTesting Ollama connection...`n" -ForegroundColor Green
        Set-Location "$PSScriptRoot\backend"
        & "C:\Video_AI_Locally\.venv\Scripts\python.exe" test_ollama.py
        Write-Host "`nPress any key to continue..."
        $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    }
    {$_ -in "q","Q"} {
        Write-Host "`nExiting..." -ForegroundColor Yellow
        exit 0
    }
    default {
        Write-Host "`nInvalid choice. Exiting..." -ForegroundColor Red
        exit 1
    }
}
