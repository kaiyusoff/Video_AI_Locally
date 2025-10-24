# Video AI Analyzer - Quick Setup Script
# This script sets up the development environment

$ErrorActionPreference = "Continue"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Video AI Analyzer - Quick Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check Python
Write-Host "Checking prerequisites..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "[OK] Python found: $pythonVersion" -ForegroundColor Green
}
catch {
    Write-Host "[FAIL] Python not found! Install from https://www.python.org/" -ForegroundColor Red
    exit 1
}

# Check Node.js
try {
    $nodeVersion = node --version 2>&1
    Write-Host "[OK] Node.js found: $nodeVersion" -ForegroundColor Green
}
catch {
    Write-Host "[FAIL] Node.js not found! Install from https://nodejs.org/" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Setting up Backend..." -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

# Navigate to backend
Set-Location backend

# Create virtual environment
if (!(Test-Path "venv")) {
    Write-Host "Creating Python virtual environment..." -ForegroundColor Yellow
    python -m venv venv
    if ($LASTEXITCODE -eq 0) {
        Write-Host "[OK] Virtual environment created" -ForegroundColor Green
    }
}
else {
    Write-Host "[OK] Virtual environment already exists" -ForegroundColor Green
}

# Activate and install
Write-Host "Installing Python dependencies..." -ForegroundColor Yellow
Write-Host "(This may take 10-20 minutes on first run)" -ForegroundColor Gray

# Create activation script command
$activateScript = ".\venv\Scripts\Activate.ps1; pip install --upgrade pip --quiet; pip install -r requirements.txt"

# Run in a new PowerShell process to handle activation properly
$result = powershell -ExecutionPolicy Bypass -Command $activateScript

# Create directories
Write-Host "Creating project directories..." -ForegroundColor Yellow
$dirs = @("logs", "models", "uploads", "outputs", "temp", "chat_history", "grpc_server\generated")
foreach ($dir in $dirs) {
    New-Item -ItemType Directory -Force -Path $dir -ErrorAction SilentlyContinue | Out-Null
}
Write-Host "[OK] Directories created" -ForegroundColor Green

# Try to generate gRPC code
Write-Host "Attempting to generate gRPC code..." -ForegroundColor Yellow
$grpcCommand = ".\venv\Scripts\Activate.ps1; python -m grpc_tools.protoc -I.\grpc_server\protos --python_out=.\grpc_server\generated --pyi_out=.\grpc_server\generated --grpc_python_out=.\grpc_server\generated .\grpc_server\protos\video_service.proto"
powershell -ExecutionPolicy Bypass -Command $grpcCommand 2>&1 | Out-Null

if (Test-Path "grpc_server\generated\video_service_pb2.py") {
    Write-Host "[OK] gRPC code generated" -ForegroundColor Green
}
else {
    Write-Host "[WARN] gRPC code generation skipped (will generate on first run)" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Setting up Frontend..." -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

Set-Location ..\frontend

Write-Host "Installing Node.js dependencies..." -ForegroundColor Yellow
Write-Host "(This may take 5-10 minutes on first run)" -ForegroundColor Gray

npm install 2>&1 | Out-Null

if ($LASTEXITCODE -eq 0) {
    Write-Host "[OK] Node.js dependencies installed" -ForegroundColor Green
}
else {
    Write-Host "[WARN] Some Node.js dependencies may have warnings" -ForegroundColor Yellow
}

Set-Location ..

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Setup Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "To start the application:" -ForegroundColor Yellow
Write-Host ""
Write-Host "1. Backend (Terminal 1):" -ForegroundColor White
Write-Host "   cd backend" -ForegroundColor Cyan
Write-Host "   .\venv\Scripts\Activate.ps1" -ForegroundColor Cyan
Write-Host "   python main.py" -ForegroundColor Cyan
Write-Host ""
Write-Host "2. Frontend (Terminal 2):" -ForegroundColor White
Write-Host "   cd frontend" -ForegroundColor Cyan
Write-Host "   npm run tauri:dev" -ForegroundColor Cyan
Write-Host ""
Write-Host "Documentation:" -ForegroundColor White
Write-Host "  - GETTING_STARTED.md - Complete overview" -ForegroundColor Gray
Write-Host "  - docs/setup_guide.md - Detailed setup" -ForegroundColor Gray
Write-Host "  - PROJECT_STATUS.md - Implementation status" -ForegroundColor Gray
Write-Host ""
Write-Host "Happy coding! 🎬✨" -ForegroundColor Green
