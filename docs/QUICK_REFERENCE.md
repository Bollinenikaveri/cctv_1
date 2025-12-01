# CCTV Security System - Quick Reference Card

## 🚀 Start System
```powershell
.\start_system.ps1
```
Then open: http://localhost:8501

## 🎯 Scan Single IP
**Dashboard:**
1. Select "Single IP" mode
2. Enter IP: `192.168.1.100`
3. Check "Fetch Real CVE Data"
4. Click "🎯 Scan Single IP"

**Command Line:**
```python
python scanner/network_scanner.py 192.168.1.100
```

## 🌐 Scan Network Range
**Dashboard:**
1. Select "IP Range" mode
2. Enter range: `192.168.1.0/24`
3. Check "Fetch Real CVE Data"
4. Click "🌐 Scan IP Range"

**API:**
```bash
curl -X POST http://localhost:8000/scan/ip-range \
  -H "Content-Type: application/json" \
  -d '{"ip_range":"192.168.1.0/24","use_cve_api":true}'
```

## 📤 Upload Dataset
**Dashboard:**
1. Click "Upload Vulnerability Dataset"
2. Select JSON or CSV file
3. Click "📤 Upload Dataset"

## 📊 View Results

### Dashboard Sections
- **CCTV Devices:** All discovered devices
- **Vulnerability Analysis:**
  - Overview: Statistics and charts
  - By Device: Detailed per-device view
  - Critical CVEs: High-priority vulnerabilities
- **ML Predictions:** Risk assessments

### Risk Levels
- 🔴 **Critical** (80-100): Immediate action required
- 🟠 **High** (60-79): High priority
- 🟡 **Medium** (40-59): Medium priority
- 🟢 **Low** (0-39): Low priority

## 🔍 CCTV Ports Detected
| Port | Service |
|------|---------|
| 80, 81, 8080, 8081, 8888 | HTTP Web Interface |
| 554, 10554 | RTSP Streaming |
| 8000 | DVR Web Interface |
| 37777 | Dahua DVR |
| 34567 | Hikvision SADP |
| 9000 | DVR Control |

## 📁 File Structure
```
cctv_security_system/
├── scanner/
│   ├── network_scanner.py    # Network scanning
│   ├── cve_fetcher.py         # CVE data from NVD
│   └── cve_cache/             # Cached CVE data
├── backend/
│   └── main_api.py            # API endpoints
├── dashboard/
│   └── app.py                 # Web UI
├── data/
│   └── uploaded_datasets/     # Uploaded datasets
└── start_system.ps1           # Quick start script
```

## 🔧 API Endpoints

### Health Check
```
GET http://localhost:8000/health
```

### Scan Single IP
```
POST http://localhost:8000/scan/single-ip
Body: {"ip_address":"192.168.1.100","use_cve_api":true}
```

### Scan IP Range
```
POST http://localhost:8000/scan/ip-range
Body: {"ip_range":"192.168.1.0/24","use_cve_api":true}
```

### Upload Dataset
```
POST http://localhost:8000/upload/vulnerability-dataset
Body: multipart/form-data with file
```

### Get Devices
```
GET http://localhost:8000/devices
```

### Get Overview
```
GET http://localhost:8000/overview
```

### ML Predictions
```
POST http://localhost:8000/ml/predict/all
```

### API Documentation
```
http://localhost:8000/docs
```

## 🛡️ Supported Manufacturers
- Hikvision
- Dahua
- Axis
- Vivotek
- Foscam
- Panasonic
- Sony
- Bosch
- CP Plus
- Generic CCTV devices

## 💾 Dataset Format

### JSON
```json
[
  {
    "cve_id": "CVE-2021-36260",
    "description": "Description here",
    "cvss_score": 9.8,
    "severity": "CRITICAL",
    "vendor": "Hikvision"
  }
]
```

### CSV
```csv
cve_id,description,cvss_score,severity,vendor
CVE-2021-36260,Description,9.8,CRITICAL,Hikvision
```

## ⚡ Performance Tips
- Start with small IP ranges
- CVE data is cached for 24 hours
- Use single IP scan for quick checks
- Disable CVE API for faster scans (less accurate)

## 🐛 Troubleshooting

### Backend won't start
```powershell
# Check if port 8000 is in use
netstat -ano | findstr :8000

# Kill process if needed
taskkill /PID <PID> /F

# Restart
uvicorn backend.main_api:app --reload --port 8000
```

### Dashboard won't start
```powershell
# Check if port 8501 is in use
netstat -ano | findstr :8501

# Kill process if needed
taskkill /PID <PID> /F

# Restart
streamlit run dashboard/app.py
```

### No devices found
- ✅ Verify network connectivity
- ✅ Check IP address/range is correct
- ✅ Ensure devices are powered on
- ✅ Check firewall settings

### CVE fetch fails
- ✅ Check internet connection
- ✅ NVD API may be rate-limited
- ✅ Wait a few minutes and retry
- ✅ Check `scanner/cve_cache/` directory

## 📖 Documentation
- Full Guide: `SCANNING_GUIDE.md`
- Update Summary: `UPDATE_SUMMARY.md`
- API Docs: http://localhost:8000/docs

## 🔐 Security Notes
- Only scan networks you own or have permission to scan
- CVE data is fetched from official NVD API
- All data stored locally
- No credentials required for basic features

## 📞 Quick Commands

**Start Backend:**
```powershell
uvicorn backend.main_api:app --reload --port 8000
```

**Start Dashboard:**
```powershell
streamlit run dashboard/app.py
```

**Test CVE Fetcher:**
```powershell
python scanner/cve_fetcher.py
```

**Run Tests:**
```powershell
python -m pytest tests/
```

---

**Need Help?** Check `SCANNING_GUIDE.md` for detailed instructions.
