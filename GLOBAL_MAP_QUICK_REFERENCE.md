# Global CCTV Map - Quick Reference Guide

## 🚀 Quick Start

### Access the Feature
1. Open Dashboard: http://localhost:8501
2. Navigate to **"🔐 Vulnerability Analysis & Risk Assessment"** section
3. Click **"🌍 Global CCTV Map"** tab (4th tab)

---

## 🔍 Search Examples

### By Location
```
Location: India
→ Finds all CCTV devices in India

Location: United States
→ Finds all devices in USA

Location: New York, US
→ Finds devices in New York City

Location: JP
→ Finds devices in Japan (using country code)
```

### By Model
```
Model: DS-2CD2032
→ Finds Hikvision DS-2CD2032 cameras worldwide

Model: DH-IPC-HFW
→ Finds Dahua IPC-HFW series cameras
```

### By Vendor
```
Vendor: Hikvision
→ All Hikvision devices

Vendor: Dahua
→ All Dahua devices

Vendor: Axis
→ All Axis Communications devices
```

### Combined Searches
```
Location: Singapore
Vendor: Hikvision
→ Hikvision devices in Singapore

Location: Germany
Port: 554
→ RTSP-enabled devices in Germany

Model: DS-2CD
Severity: critical
→ Critical vulnerabilities in DS-2CD series

Location: India
Vendor: Dahua
Port: 37777
Severity: high
→ High-risk Dahua DVRs in India on port 37777
```

---

## 🎯 Advanced Filters

### Port Filters
- **554**: RTSP (Real-Time Streaming Protocol)
- **37777**: DVR proprietary port
- **8000**: HTTP alternative/DVR web interface
- **8080**: HTTP proxy/DVR web interface
- **80**: HTTP web interface
- **443**: HTTPS web interface
- **23**: Telnet (high risk!)

### Severity Levels
- **Critical**: Risk Score ≥ 0.8 (Immediate action required)
- **High**: Risk Score 0.6-0.79 (Urgent attention needed)
- **Medium**: Risk Score 0.4-0.59 (Should be addressed)
- **Low**: Risk Score < 0.4 (Monitor)

### Max Results
- **10-100**: Quick searches
- **100-300**: Standard searches
- **300-500**: Comprehensive scans (slower)

---

## 📊 Understanding Results

### Summary Metrics

#### Total Devices
- Number of devices found matching criteria
- Includes all devices, even without GPS coordinates

#### Critical/High/Medium/Low Counts
- Devices classified by calculated risk score
- Based on vulnerabilities, ports, and exposure

#### Heat Intensity
- **Extreme**: Average risk ≥ 0.8 (Very dangerous region)
- **High**: Average risk ≥ 0.6 (High-risk region)
- **Moderate**: Average risk ≥ 0.4 (Medium-risk region)
- **Low**: Average risk < 0.4 (Lower-risk region)

#### Devices with Coordinates
- Only devices with GPS lat/long can be mapped
- Others appear in table but not on map

---

## 🗺️ Map Features

### Marker Colors
- 🔴 **Red**: Critical severity (Risk ≥ 0.8)
- 🟠 **Orange**: High severity (Risk 0.6-0.79)
- 🟡 **Yellow**: Medium severity (Risk 0.4-0.59)
- 🟢 **Green**: Low severity (Risk < 0.4)

### Popup Information
Click any marker to see:
- **Device Model**: Product name and version
- **IP Address**: Public IP of the device
- **Location**: Country and city
- **Port & Protocol**: Open port and service type
- **Risk Score**: Calculated risk (0.0 - 1.0)
- **Severity**: Risk classification
- **CVE Count**: Number of known vulnerabilities
- **ISP & Organization**: Internet service provider

### Map Controls
- **Zoom**: Mouse wheel or +/- buttons
- **Pan**: Click and drag
- **Tooltip**: Hover over marker for quick info
- **Popup**: Click marker for detailed info

---

## 💾 Export Options

### CSV Download
Click **"📥 Download Device List (CSV)"** to export:
- IP Address
- Product
- Country
- City
- Port
- Risk Score
- Severity
- CVE Count
- ISP

**Use Cases:**
- Import into spreadsheet for analysis
- Create reports for clients
- Track devices for remediation
- Integration with other tools

---

## 🔑 API Configuration

### Shodan API Key
**Location**: `config/settings.json`

```json
{
  "SHODAN_API_KEY": "9XLSlyKvkvhv5TmiCiheyuFHcX0PdUBQ"
}
```

### Check API Status
- Go to **"🌍 Global CCTV Map"** tab
- Before searching, you'll see your API info
- Or use: http://127.0.0.1:8000/map/api-info

### API Limits
- **Free Plan**: 100 results/month
- **Small Business**: 10,000 results/month
- **Enterprise**: Unlimited results

---

## ⚠️ Common Issues

### "No devices with GPS coordinates found"
**Solution:**
- Try broader search (e.g., country instead of city)
- Increase max_results
- Not all Shodan data includes GPS
- Some results have city/country but no lat/long

### "Search timed out"
**Solution:**
- Reduce max_results to 50-100
- Add more specific filters (location, vendor, model)
- Check internet connection
- Verify Shodan API is responding

### "Shodan API key not found"
**Solution:**
- Check `config/settings.json` exists
- Verify `SHODAN_API_KEY` field is present
- Ensure key is valid (32 characters)
- Restart backend after updating config

### "No results found"
**Solution:**
- Try different search terms
- Verify country name/code is correct
- Remove severity filter for broader results
- Check if model name is exact match

---

## 📈 Search Strategy Tips

### 1. Start Broad, Then Narrow
```
Step 1: Location: "India" (get overview)
Step 2: Add Vendor: "Hikvision" (narrow down)
Step 3: Add Severity: "critical" (focus on high-risk)
```

### 2. Use Country Codes for Speed
```
Instead of: "United States"
Use: "US"

Instead of: "United Kingdom"
Use: "GB"
```

### 3. Search Specific Vulnerable Models
```
Known vulnerable models:
- DS-2CD2032 (Hikvision)
- DH-IPC-HFW (Dahua)
- AXIS M3004 (Axis)
```

### 4. Target High-Risk Ports
```
Port 23 (Telnet): Usually critical
Port 554 (RTSP): Often exposed
Port 37777 (DVR): Proprietary, high risk
```

### 5. Filter by ISP for Specific Networks
```
Search for devices on specific ISPs
Check "Organization" field in results
```

---

## 🎯 Use Cases

### 1. **Vulnerability Assessment**
- Find all devices in client's country
- Export to CSV for reporting
- Prioritize by severity

### 2. **Threat Intelligence**
- Track specific vulnerable models
- Monitor global exposure trends
- Identify high-risk regions

### 3. **Penetration Testing**
- Discover publicly exposed devices
- Identify misconfigurations
- Test for default credentials

### 4. **Security Research**
- Analyze vendor security posture
- Study regional security patterns
- Track CVE impact globally

### 5. **Client Reporting**
- Generate visual maps for presentations
- Export device lists for documentation
- Show risk distribution by region

---

## 🔧 Troubleshooting Commands

### Restart Backend
```powershell
cd "c:\Users\kaver\Downloads\cctv_security_system\cctv_security_system"
python backend\main_api.py
```

### Restart Dashboard
```powershell
cd "c:\Users\kaver\Downloads\cctv_security_system\cctv_security_system"
streamlit run dashboard\app.py
```

### Check API Info
```powershell
curl http://127.0.0.1:8000/map/api-info
```

### Test Search Endpoint
```powershell
$body = @{location="India"; max_results=10} | ConvertTo-Json
Invoke-WebRequest -Uri "http://127.0.0.1:8000/map/search" -Method POST -Body $body -ContentType "application/json"
```

---

## 📞 Quick Reference URLs

| Service | URL | Description |
|---------|-----|-------------|
| Dashboard | http://localhost:8501 | Main Streamlit UI |
| Backend API | http://127.0.0.1:8000 | FastAPI server |
| API Docs | http://127.0.0.1:8000/docs | Swagger UI |
| Map Search | http://127.0.0.1:8000/map/search | Search endpoint |
| API Info | http://127.0.0.1:8000/map/api-info | Shodan API status |

---

## 🌍 Supported Countries (Examples)

### Popular Search Locations
- **Asia**: India (IN), China (CN), Japan (JP), Singapore (SG), South Korea (KR)
- **Europe**: Germany (DE), UK (GB), France (FR), Italy (IT), Spain (ES)
- **North America**: USA (US), Canada (CA), Mexico (MX)
- **Middle East**: UAE (AE), Saudi Arabia (SA), Israel (IL)
- **Oceania**: Australia (AU), New Zealand (NZ)

Full list available in `utils/country_codes.py`

---

## 💡 Pro Tips

1. **Save Frequent Searches**: Take note of successful query combinations
2. **Export Early**: Download CSV before refreshing page
3. **Check API Credits**: Monitor usage to avoid hitting limits
4. **Combine Filters**: Use multiple filters for precise results
5. **Watch Map Zoom**: Zoom out if markers are clustered
6. **Read Popups**: Critical details are in marker popups
7. **Use Severity Filter**: Focus on critical/high for priority targets
8. **Bookmark Dashboard**: Quick access to http://localhost:8501

---

*Last Updated: December 1, 2024*
*For detailed documentation, see: GLOBAL_CCTV_MAP_INTEGRATION.md*
