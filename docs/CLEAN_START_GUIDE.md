# CCTV Security VAPT Framework - Clean Start Guide

## ✅ Changes Implemented

### 1. **Database Cleared**
- All static/sample data removed (754 devices, 2592 pentest results, 2439 predictions)
- Database now starts completely empty

### 2. **Simulated Scan Removed**
- Removed simulated scan endpoint from backend
- Removed simulated test option from dashboard
- Only real data sources available:
  - File upload
  - Network scanning (Single IP or IP Range)

### 3. **Empty State by Default**
- Dashboard shows welcome screen when no data exists
- No default records, dummy entries, or pre-filled information
- Data only appears after user action

## 🚀 How to Start the System

### Option 1: Quick Start (Clean State)
```powershell
cd C:\Users\kaver\Downloads\cctv_security_system\cctv_security_system
.\start_clean.ps1
```

This will:
1. Clear the database
2. Start backend server
3. Start dashboard
4. Ensure empty state

### Option 2: Manual Start
```powershell
# Terminal 1 - Clear database
cd C:\Users\kaver\Downloads\cctv_security_system\cctv_security_system
python scripts/clear_database.py

# Terminal 2 - Start backend
python backend/main_api.py

# Terminal 3 - Start dashboard
streamlit run dashboard/app.py
```

## 📊 Dashboard Behavior

### Empty State (No Data)
- Shows welcome screen with 3 action cards
- Lists key features
- No metrics, charts, or tables visible

### After Data Upload
- Metrics appear (devices, risks, predictions)
- Charts render (manufacturer distribution, risk levels)
- Tables populate with device details
- Vulnerability analysis tabs show data

### After Project Restart
- Database remains cleared
- Dashboard returns to empty state
- User must upload file again to see data

## 📤 How to Populate Data

### Method 1: Upload Dataset File
1. Click "📤 Upload Dataset" in sidebar
2. Choose JSON or CSV file
3. Click "📥 Process Dataset"
4. Dashboard automatically refreshes with uploaded data

### Method 2: Network Scan (Advanced)
1. Select "🎯 Single IP" or "🌐 IP Range"
2. Enter IP address/range
3. Enable "🔐 Fetch Real CVE Data" (optional)
4. Click "🚀 Start Scan"
5. Results appear in dashboard

## 📁 File Format for Upload

### JSON Format
```json
[
  {
    "ip_address": "192.168.1.100",
    "manufacturer": "Hikvision",
    "model": "DS-2CD2032-I",
    "firmware_version": "V5.5.0",
    "country": "United States",
    "country_code": "US",
    "city": "New York",
    "device_type": "IP Camera",
    "risk_score": 85,
    "vulnerabilities": [
      {
        "cve_id": "CVE-2021-36260",
        "name": "Command Injection",
        "cvss_score": 9.8,
        "severity": "CRITICAL"
      }
    ]
  }
]
```

### CSV Format
Headers: `ip_address,manufacturer,model,firmware_version,country,risk_score`

## 🗑️ To Clear Data Manually

```powershell
python scripts/clear_database.py
```

Then refresh the dashboard browser page.

## ⚠️ Important Notes

- **No static data**: System starts completely empty
- **No simulated mode**: Removed to ensure clean state
- **File upload only**: Primary method to populate dashboard
- **Persistent across restarts**: Database cleared on each start using `start_clean.ps1`
- **Network scanning**: Still available for advanced users

## 🎯 Accessing the System

- **Dashboard**: http://localhost:8501
- **Backend API**: http://127.0.0.1:8000
- **API Docs**: http://127.0.0.1:8000/docs

---

**Status**: ✅ System configured for clean, empty startup with data only from file uploads
