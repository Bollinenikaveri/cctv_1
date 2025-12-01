# CCTV Security System - Quick Start Script
# Run this script to start the complete system

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "CCTV Security System - Quick Start" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if in correct directory
$currentDir = Get-Location
Write-Host "Current Directory: $currentDir" -ForegroundColor Yellow

# Check if Python is installed
Write-Host ""
Write-Host "Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Python not found! Please install Python 3.8 or higher." -ForegroundColor Red
    exit 1
}

# Install dependencies
Write-Host ""
Write-Host "Installing/Updating dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt --quiet

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Dependencies installed successfully" -ForegroundColor Green
} else {
    Write-Host "✗ Failed to install dependencies" -ForegroundColor Red
    exit 1
}

# Create necessary directories
Write-Host ""
Write-Host "Creating necessary directories..." -ForegroundColor Yellow
$dirs = @("scanner/cve_cache", "data/uploaded_datasets", "logs")
foreach ($dir in $dirs) {
    if (-not (Test-Path $dir)) {
        New-Item -ItemType Directory -Path $dir -Force | Out-Null
        Write-Host "  Created: $dir" -ForegroundColor Gray
    }
}
Write-Host "✓ Directories ready" -ForegroundColor Green

# Start backend API
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Starting Backend API Server..." -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Backend will be available at: http://localhost:8000" -ForegroundColor Yellow
Write-Host "API Documentation: http://localhost:8000/docs" -ForegroundColor Yellow
Write-Host ""

# Start backend in a new window
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$currentDir'; Write-Host 'Starting Backend API...' -ForegroundColor Cyan; uvicorn backend.main_api:app --reload --host 0.0.0.0 --port 8000"

# Wait for backend to start
Write-Host "Waiting for backend to start..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

# Check if backend is running
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -TimeoutSec 5 -UseBasicParsing
    Write-Host "✓ Backend API is running" -ForegroundColor Green
} catch {
    Write-Host "⚠ Backend may still be starting..." -ForegroundColor Yellow
}

# Start dashboard
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Starting Streamlit Dashboard..." -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Dashboard will be available at: http://localhost:8501" -ForegroundColor Yellow
Write-Host ""

# Start dashboard in a new window
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$currentDir'; Write-Host 'Starting Streamlit Dashboard...' -ForegroundColor Cyan; streamlit run dashboard/app.py"

# Wait a moment
Start-Sleep -Seconds 3

# Final instructions
Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "System Started Successfully!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "📊 Dashboard: http://localhost:8501" -ForegroundColor Cyan
Write-Host "🔧 API: http://localhost:8000" -ForegroundColor Cyan
Write-Host "📖 API Docs: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host ""
Write-Host "Quick Start Guide:" -ForegroundColor Yellow
Write-Host "1. Open the dashboard at http://localhost:8501" -ForegroundColor White
Write-Host "2. Choose scan mode: Single IP, IP Range, or Simulated" -ForegroundColor White
Write-Host "3. Enter IP address (e.g., 192.168.1.100) or range (e.g., 192.168.1.0/24)" -ForegroundColor White
Write-Host "4. Check 'Fetch Real CVE Data' for vulnerability analysis" -ForegroundColor White
Write-Host "5. Click scan button and wait for results" -ForegroundColor White
Write-Host ""
Write-Host "To scan from command line:" -ForegroundColor Yellow
Write-Host "  python scanner/network_scanner.py 192.168.1.0/24" -ForegroundColor Gray
Write-Host ""
Write-Host "To test CVE fetcher:" -ForegroundColor Yellow
Write-Host "  python scanner/cve_fetcher.py" -ForegroundColor Gray
Write-Host ""
Write-Host "Press Ctrl+C in the terminal windows to stop the services" -ForegroundColor Yellow
Write-Host ""
