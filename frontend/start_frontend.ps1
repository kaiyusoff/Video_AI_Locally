# Start Frontend - Tauri Development Server
# This script sets up the PATH and starts the Tauri dev server

Write-Host "Setting up Node.js environment..." -ForegroundColor Cyan

# Add Node.js to PATH for this session
$env:Path = "C:\Program Files\nodejs;" + $env:Path

# Add Rust/Cargo to PATH for this session
$cargoPath = "$env:USERPROFILE\.cargo\bin"
if (Test-Path $cargoPath) {
    $env:Path = "$cargoPath;" + $env:Path
} else {
    Write-Host "WARNING: Rust/Cargo not found at $cargoPath" -ForegroundColor Yellow
    Write-Host "Tauri requires Rust. Install from: https://rustup.rs/" -ForegroundColor Yellow
}

# Verify Node.js is available
Write-Host "Checking Node.js installation..." -ForegroundColor Cyan
node --version
npm --version

# Verify Rust is available
Write-Host "Checking Rust installation..." -ForegroundColor Cyan
cargo --version

Write-Host "`nStarting Tauri development server..." -ForegroundColor Green
Write-Host "This will:" -ForegroundColor Yellow
Write-Host "  1. Build the React frontend (Vite)" -ForegroundColor Yellow
Write-Host "  2. Build the Tauri Rust backend" -ForegroundColor Yellow
Write-Host "  3. Launch the desktop application" -ForegroundColor Yellow
Write-Host "`nPlease wait, this may take a minute on first run...`n" -ForegroundColor Yellow

# Navigate to frontend directory
Set-Location -Path $PSScriptRoot

# Run the Tauri dev command
npm run tauri:dev
