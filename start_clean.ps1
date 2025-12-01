# ====================================================================
# CCTV Security VAPT Framework - Clean Startup Script
# ====================================================================
# This script ensures the system starts with an empty database
# Data will only appear after user uploads a file
# ====================================================================

Write-Host "🚀 Starting CCTV Security VAPT Framework..." -ForegroundColor Cyan
Write-Host ""

# Navigate to project directory
Set-Location -Path "C:\Users\kaver\Downloads\cctv_security_system\cctv_security_system"

# Step 1: Clear database to ensure empty state
Write-Host "🗑️  Clearing database (removing all static data)..." -ForegroundColor Yellow
python scripts/clear_database.py

Write-Host ""
Write-Host "✅ Database cleared - Dashboard will start empty" -ForegroundColor Green
Write-Host ""

# Step 2: Start Backend API
Write-Host "🔧 Starting Backend API Server..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd C:\Users\kaver\Downloads\cctv_security_system\cctv_security_system; python backend/main_api.py"

# Wait for backend to initialize
Start-Sleep -Seconds 3

# Step 3: Start Streamlit Dashboard
Write-Host "🎨 Starting Dashboard..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd C:\Users\kaver\Downloads\cctv_security_system\cctv_security_system; streamlit run dashboard/app.py"

Write-Host ""
Write-Host "✅ System Started Successfully!" -ForegroundColor Green
Write-Host ""
Write-Host "📊 Dashboard: http://localhost:8501" -ForegroundColor White
Write-Host "🔧 Backend API: http://127.0.0.1:8000" -ForegroundColor White
Write-Host "📖 API Docs: http://127.0.0.1:8000/docs" -ForegroundColor White
Write-Host ""
Write-Host "⚠️  IMPORTANT:" -ForegroundColor Yellow
Write-Host "   - Dashboard starts EMPTY (no static data)" -ForegroundColor White
Write-Host "   - Upload a file to see data visualizations" -ForegroundColor White
Write-Host "   - Or scan a network IP/range" -ForegroundColor White
Write-Host ""
