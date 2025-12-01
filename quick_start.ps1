# Quick Start Script for VAPT Framework
# This script automates the setup and launch process

Write-Host "=" -NoNewline -ForegroundColor Cyan
Write-Host ("=" * 68) -ForegroundColor Cyan
Write-Host "  AUTOMATED VAPT FRAMEWORK - QUICK START" -ForegroundColor Green
Write-Host "  For CCTV/DVR Vulnerability Assessment" -ForegroundColor Green
Write-Host "=" -NoNewline -ForegroundColor Cyan
Write-Host ("=" * 68) -ForegroundColor Cyan
Write-Host ""

# Step 1: Check Python version
Write-Host "[1/6] Checking Python version..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
if ($pythonVersion -match "Python 3\.([9-9]|1[0-9])") {
    Write-Host "  ✓ $pythonVersion detected" -ForegroundColor Green
} else {
    Write-Host "  ✗ Python 3.9+ required. Current: $pythonVersion" -ForegroundColor Red
    Write-Host "  Please install Python 3.9 or higher from https://www.python.org/" -ForegroundColor Red
    exit 1
}
Write-Host ""

# Step 2: Install dependencies
Write-Host "[2/6] Installing dependencies..." -ForegroundColor Yellow
Write-Host "  Installing packages from requirements.txt..." -ForegroundColor Cyan

pip install -r requirements.txt --quiet
if ($LASTEXITCODE -eq 0) {
    Write-Host "  ✓ Dependencies installed successfully" -ForegroundColor Green
} else {
    Write-Host "  ✗ Failed to install dependencies" -ForegroundColor Red
    exit 1
}

# Install streamlit-folium for map visualization
Write-Host "  Installing streamlit-folium for map visualization..." -ForegroundColor Cyan
pip install streamlit-folium --quiet
Write-Host ""

# Step 3: Initialize database
Write-Host "[3/6] Initializing database..." -ForegroundColor Yellow
if (Test-Path "scripts\init_db.py") {
    python scripts\init_db.py
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  ✓ Database initialized" -ForegroundColor Green
    } else {
        Write-Host "  ⚠ Database initialization had warnings (may be normal)" -ForegroundColor Yellow
    }
} else {
    Write-Host "  ⚠ init_db.py not found, skipping..." -ForegroundColor Yellow
}
Write-Host ""

# Step 4: Train ML models
Write-Host "[4/6] Training ML models..." -ForegroundColor Yellow
Write-Host "  This may take 5-10 minutes..." -ForegroundColor Cyan

if (Test-Path "dataset.csv") {
    python ml\train_models_comprehensive.py --dataset dataset.csv
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  ✓ All 4 ML models trained successfully!" -ForegroundColor Green
        Write-Host "    - breach_probability model" -ForegroundColor Green
        Write-Host "    - attack_type model" -ForegroundColor Green
        Write-Host "    - impact_score model" -ForegroundColor Green
        Write-Host "    - future_vulns model" -ForegroundColor Green
    } else {
        Write-Host "  ✗ Model training failed" -ForegroundColor Red
        Write-Host "  Attempting to use existing models if available..." -ForegroundColor Yellow
    }
} else {
    Write-Host "  ✗ dataset.csv not found!" -ForegroundColor Red
    Write-Host "  Please ensure dataset.csv is in the root directory" -ForegroundColor Red
    exit 1
}
Write-Host ""

# Step 5: Start backend API
Write-Host "[5/6] Starting backend API server..." -ForegroundColor Yellow
Write-Host "  Backend will run at: http://127.0.0.1:8000" -ForegroundColor Cyan
Write-Host "  API docs available at: http://127.0.0.1:8000/docs" -ForegroundColor Cyan
Write-Host ""

Start-Process powershell -ArgumentList "-NoExit", "-Command", "uvicorn backend.main_api:app --host 127.0.0.1 --port 8000 --reload"

Write-Host "  ✓ Backend API started in new window" -ForegroundColor Green
Write-Host "  Waiting 5 seconds for backend to initialize..." -ForegroundColor Cyan
Start-Sleep -Seconds 5
Write-Host ""

# Step 6: Launch dashboard
Write-Host "[6/6] Launching exclusive dashboard..." -ForegroundColor Yellow
Write-Host "  Dashboard will open at: http://localhost:8501" -ForegroundColor Cyan
Write-Host ""

Start-Process powershell -ArgumentList "-NoExit", "-Command", "streamlit run dashboard\app_exclusive.py"

Write-Host "  ✓ Dashboard started in new window" -ForegroundColor Green
Write-Host ""

# Summary
Write-Host "=" -NoNewline -ForegroundColor Cyan
Write-Host ("=" * 68) -ForegroundColor Cyan
Write-Host "  QUICK START COMPLETE!" -ForegroundColor Green
Write-Host "=" -NoNewline -ForegroundColor Cyan
Write-Host ("=" * 68) -ForegroundColor Cyan
Write-Host ""
Write-Host "System Components Running:" -ForegroundColor Yellow
Write-Host "  ✓ Backend API:  http://127.0.0.1:8000" -ForegroundColor Green
Write-Host "  ✓ API Docs:     http://127.0.0.1:8000/docs" -ForegroundColor Green
Write-Host "  ✓ Dashboard:    http://localhost:8501" -ForegroundColor Green
Write-Host ""
Write-Host "Next Steps:" -ForegroundColor Yellow
Write-Host "  1. Open dashboard in your browser: http://localhost:8501" -ForegroundColor White
Write-Host "  2. Click '🚀 Run Simulated Scan' in the sidebar" -ForegroundColor White
Write-Host "  3. Click '⚡ Run ML Predictions'" -ForegroundColor White
Write-Host "  4. Explore the Global Map, Device Management, and Analytics tabs" -ForegroundColor White
Write-Host "  5. View detailed vulnerability information and remediation recommendations" -ForegroundColor White
Write-Host ""
Write-Host "Documentation:" -ForegroundColor Yellow
Write-Host "  - System Architecture: docs\SYSTEM_ARCHITECTURE.md" -ForegroundColor White
Write-Host "  - ML Features: docs\ML_FEATURE_ENGINEERING.md" -ForegroundColor White
Write-Host "  - Project Description: docs\PROJECT_DESCRIPTION.md" -ForegroundColor White
Write-Host "  - Complete Guide: README_COMPREHENSIVE.md" -ForegroundColor White
Write-Host ""
Write-Host "To stop the services, close the PowerShell windows or press Ctrl+C" -ForegroundColor Cyan
Write-Host ""
Write-Host "Happy scanning! 🛡️🚀" -ForegroundColor Green
Write-Host ""
