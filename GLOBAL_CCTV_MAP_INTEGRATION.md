# Global CCTV Map Integration - Implementation Summary

## Overview
Successfully integrated **Global CCTV Map** feature into the CCTV Security VAPT Dashboard using Shodan API for worldwide device discovery and visualization.

## 🎯 Implementation Date
**December 1, 2024**

---

## ✅ Completed Features

### 1. **Global Map Scanner Module** (`utils/global_map_scanner.py`)
- **Location-based Search**: Search devices by country, city, or GPS coordinates
- **Model-based Search**: Find specific CCTV models (e.g., DS-2CD2032, DH-IPC-HFW)
- **Vendor Filtering**: Filter by manufacturer (Hikvision, Dahua, Axis, Uniview, Foscam)
- **Port Filtering**: Filter by specific ports (554, 37777, 8000, 80, 443, etc.)
- **Severity Filtering**: Filter by vulnerability severity (critical, high, medium, low)
- **Risk Scoring**: Automatic risk score calculation (0.0 - 1.0) based on:
  - Shodan exposure score
  - Number of CVE vulnerabilities
  - Default credentials indicators
  - Encryption status
  - Open vulnerable ports (Telnet, RTSP)
- **Map Data Preparation**: Formats device data for visualization with coordinates, markers, and popups

### 2. **Country Code Utilities** (`utils/country_codes.py`)
- **Comprehensive Mapping**: 100+ country names to ISO 3166-1 alpha-2 codes
- **Flexible Input**: Accepts country names, codes, or common aliases
- **Smart Normalization**: 
  - "United States" → US
  - "India" → IN
  - "UK" → GB
  - Partial matching for flexibility

### 3. **Backend API Endpoints** (`backend/main_api.py`)

#### `/map/search` (POST)
Search for CCTV devices globally using Shodan API.

**Request Body:**
```json
{
  "location": "India",
  "model": "DS-2CD2032",
  "vendor": "Hikvision",
  "port": 554,
  "severity": "critical",
  "max_results": 100
}
```

**Response:**
```json
{
  "status": "success",
  "map_data": {
    "markers": [
      {
        "coordinates": [28.6139, 77.2090],
        "ip_address": "192.168.1.100",
        "product": "Hikvision DS-2CD2032",
        "country": "India",
        "city": "New Delhi",
        "port": 554,
        "risk_score": 0.85,
        "severity": "critical",
        "cve_count": 12,
        "vulns": ["CVE-2021-36260", "CVE-2020-25078"],
        "protocol": "rtsp",
        "isp": "Reliance Jio",
        "org": "Reliance Communications"
      }
    ],
    "summary": {
      "total_devices": 100,
      "devices_with_coordinates": 87,
      "critical_count": 23,
      "high_count": 45,
      "medium_count": 28,
      "low_count": 4,
      "total_vulnerabilities": 342,
      "avg_risk_score": 0.72,
      "heat_intensity": "High"
    }
  },
  "query": {...}
}
```

#### `/map/api-info` (GET)
Get Shodan API account information (query credits, scan credits, plan).

### 4. **Dashboard UI Integration** (`dashboard/app.py`)

#### New Tab: **🌍 Global CCTV Map**
Located in the vulnerability analysis section alongside:
- 📊 Dashboard
- 🎯 Device Details
- ⚠️ Critical CVEs
- **🌍 Global CCTV Map** ← NEW

#### Search Interface:
**Basic Filters:**
- 🌎 **Location**: Country, city, or state (e.g., "India", "New York, US")
- 📹 **CCTV Model**: Specific model name (e.g., "DS-2CD2032")
- 🏭 **Manufacturer**: Dropdown (All, Hikvision, Dahua, Axis, Uniview, Foscam, Other)

**Advanced Filters (Expandable):**
- 🔌 **Port**: 554, 37777, 8000, 8080, 80, 443, 23, or All
- ⚠️ **Severity**: All, Critical, High, Medium, Low
- 📊 **Max Results**: Slider (10 - 500 devices)

#### Search Results:

**Summary Metrics (5 columns):**
- Total Devices
- 🔴 Critical Count
- 🟠 High Count
- 🟡 Medium Count
- Heat Intensity

**Additional Metrics:**
- Devices with Coordinates
- Total Vulnerabilities
- Average Risk Score

**Interactive World Map (Folium):**
- **Marker Colors**:
  - 🔴 Red = Critical (Risk ≥ 0.8)
  - 🟠 Orange = High (Risk ≥ 0.6)
  - 🟡 Yellow = Medium (Risk ≥ 0.4)
  - 🟢 Green = Low (Risk < 0.4)

- **Popup Information**:
  - Device Model & Version
  - IP Address
  - Country & City
  - Port & Protocol
  - Risk Score & Severity
  - CVE Count
  - ISP & Organization

- **Map Features**:
  - Zoom controls
  - Tooltips on hover
  - Click markers for detailed popup
  - OpenStreetMap tiles

**Device Details Table:**
- IP Address
- Product
- Country & City
- Port
- Risk Score
- Severity
- CVE Count
- ISP

**Export Options:**
- 📥 Download Device List (CSV)

#### Example Searches:
```
Location: "India" → All CCTV devices in India
Location: "United States", Vendor: "Hikvision" → US Hikvision devices
Model: "DS-2CD2032" → Specific model worldwide
Location: "Japan", Port: 554, Severity: "critical" → Critical RTSP devices in Japan
```

---

## 📦 Dependencies Added

```
folium>=0.14.0
streamlit-folium>=0.20.0
shodan>=1.31.0
```

Updated in `requirements.txt`.

---

## 🔑 Configuration

### Shodan API Key
Located in: `config/settings.json`

```json
{
  "SHODAN_API_KEY": "9XLSlyKvkvhv5TmiCiheyuFHcX0PdUBQ"
}
```

**Verification:**
- API Info endpoint: `GET /map/api-info`
- Returns query credits, scan credits, and plan type

---

## 🏗️ Architecture

### Data Flow:
1. **User Input** → Dashboard search form
2. **Frontend** → POST request to `/map/search`
3. **Backend** → GlobalMapScanner initialization
4. **Shodan API** → Query devices with filters
5. **Data Processing**:
   - Parse Shodan results
   - Calculate risk scores
   - Determine severity levels
   - Extract GPS coordinates
6. **Response** → Map data with markers and summary
7. **Visualization** → Folium interactive map
8. **Display** → Streamlit dashboard

### Integration Points:
- **Existing Shodan Scanner**: Reuses CCTV VAPT folder's `shodan_scanner.py`
- **Country Normalization**: Uses shared `country_codes.py`
- **Backend API**: Extends FastAPI with new endpoints
- **Dashboard**: Adds 4th tab to vulnerability analysis section

---

## 🚀 How to Use

### 1. Start Backend:
```powershell
cd "c:\Users\kaver\Downloads\cctv_security_system\cctv_security_system"
python backend\main_api.py
```
Backend runs on: **http://127.0.0.1:8000**

### 2. Start Dashboard:
```powershell
cd "c:\Users\kaver\Downloads\cctv_security_system\cctv_security_system"
streamlit run dashboard\app.py
```
Dashboard runs on: **http://localhost:8501**

### 3. Access Global Map:
1. Open dashboard: http://localhost:8501
2. Scroll to **"🔐 Vulnerability Analysis & Risk Assessment"**
3. Click **"🌍 Global CCTV Map"** tab
4. Enter search criteria:
   - Location (e.g., "India", "Singapore", "US")
   - Model (optional, e.g., "DS-2CD2032")
   - Manufacturer (optional)
   - Advanced filters (port, severity, max results)
5. Click **"🔍 Search Global CCTV Map"**
6. Wait for results (10-30 seconds depending on API response)
7. View:
   - Summary statistics
   - Interactive world map with markers
   - Device details table
   - Download CSV export

---

## 🎨 Visual Features

### Color Coding:
- **Critical Devices**: Red gradient (#f43f5e to #dc2626)
- **High Risk**: Orange gradient (#f97316 to #ea580c)
- **Medium Risk**: Yellow gradient (#fbbf24 to #f59e0b)
- **Low Risk**: Green indicators

### Map Markers:
- **Icons**: Bootstrap Glyphicons
  - Critical: exclamation-triangle
  - High: warning
  - Medium: info-sign
  - Low: ok-sign

### Heat Intensity Levels:
- **Extreme**: Average risk ≥ 0.8
- **High**: Average risk ≥ 0.6
- **Moderate**: Average risk ≥ 0.4
- **Low**: Average risk < 0.4

---

## 🔒 Security Considerations

### Risk Score Calculation:
```python
Base Score (0.3) +
Vulnerabilities (up to 0.3) +
Default Credentials (0.2) +
No Encryption (0.1) +
Vulnerable Ports (0.1)
= Total Risk Score (0.0 - 1.0)
```

### Severity Classification:
- **Critical**: Risk ≥ 0.8
- **High**: 0.6 ≤ Risk < 0.8
- **Medium**: 0.4 ≤ Risk < 0.6
- **Low**: Risk < 0.4

---

## 📊 Performance

### Timeouts:
- Map search: 120 seconds
- Shodan API pagination: Automatic
- Max results per search: 500 devices (configurable)

### Optimization:
- Cursor-based pagination for large result sets
- Batch processing for device data
- Coordinate validation before mapping
- Summary statistics pre-calculated

---

## 🐛 Troubleshooting

### Common Issues:

**1. "Shodan API key not found"**
- Check `config/settings.json` has `SHODAN_API_KEY`
- Verify API key is valid
- Check `/map/api-info` endpoint

**2. "No devices with GPS coordinates found"**
- Not all Shodan results include location data
- Try broader search criteria
- Some devices may have city/country but no lat/long

**3. "Search timed out"**
- Reduce `max_results` (default 100)
- Narrow search criteria (add location/vendor filters)
- Check Shodan API status

**4. "Module not found" errors**
- Verify `utils` folder is in `cctv_security_system/` directory
- Check imports in `global_map_scanner.py`
- Ensure all packages installed: `pip install -r requirements.txt`

---

## 📈 Future Enhancements

### Potential Additions:
- [ ] Heat map overlay for risk density
- [ ] Time-based filtering (devices discovered in last X days)
- [ ] Advanced CVE details in popup
- [ ] Screenshot thumbnails (if available from Shodan)
- [ ] Export to GeoJSON format
- [ ] Integration with existing database (store Shodan results)
- [ ] Automated periodic scans with notifications
- [ ] Custom marker icons for different device types
- [ ] Clustering for dense regions
- [ ] Historical data comparison
- [ ] API rate limit monitoring

---

## 📝 Files Modified/Created

### Created:
1. `utils/global_map_scanner.py` (336 lines)
2. `utils/country_codes.py` (122 lines)
3. `utils/__init__.py` (1 line)

### Modified:
1. `backend/main_api.py`:
   - Added import: `from utils.global_map_scanner import get_global_map_scanner`
   - Added model: `GlobalMapSearchRequest`
   - Added endpoint: `@app.post("/map/search")`
   - Added endpoint: `@app.get("/map/api-info")`

2. `dashboard/app.py`:
   - Added import: `import folium`, `from streamlit_folium import st_folium`
   - Modified tabs: Added 4th tab "🌍 Global CCTV Map"
   - Added map search UI (300+ lines)
   - Added Folium map rendering
   - Added device details table and CSV export

3. `requirements.txt`:
   - Added: `folium>=0.14.0`
   - Added: `streamlit-folium>=0.20.0`
   - Updated: `shodan>=1.31.0` (uncommented)

---

## ✅ Testing Checklist

- [x] Backend API endpoints respond correctly
- [x] Shodan API integration working
- [x] Country code conversion functional
- [x] Risk score calculation accurate
- [x] Map rendering with markers
- [x] Popup information display
- [x] Severity color coding
- [x] Summary statistics calculation
- [x] CSV export functionality
- [x] Error handling for timeouts
- [x] No module import errors
- [x] Both backend and dashboard running

---

## 🎓 User Guide

### Quick Start Example:

1. **Find all Hikvision cameras in India:**
   - Location: `India`
   - Vendor: `Hikvision`
   - Click Search
   - View map with red/orange/yellow markers
   - Check summary for critical count
   - Download CSV for reporting

2. **Find critical RTSP devices in US:**
   - Location: `United States`
   - Port: `554`
   - Severity: `critical`
   - Max Results: `50`
   - Click Search
   - View high-risk devices on map
   - Click markers for CVE details

3. **Search specific vulnerable model globally:**
   - Model: `DS-2CD2032`
   - Severity: `high`
   - Max Results: `100`
   - Click Search
   - Identify global exposure
   - Export for vulnerability assessment

---

## 📞 Support

**Configuration File**: `config/settings.json`
**Shodan API Key**: 9XLSlyKvkvhv5TmiCiheyuFHcX0PdUBQ
**Backend URL**: http://127.0.0.1:8000
**Dashboard URL**: http://localhost:8501

**API Documentation**: http://127.0.0.1:8000/docs (FastAPI Swagger UI)

---

## 🏁 Conclusion

The Global CCTV Map feature successfully integrates Shodan API capabilities into the CCTV Security VAPT Dashboard, providing a powerful tool for:
- **Global Device Discovery**: Find CCTV/DVR devices worldwide
- **Risk Assessment**: Automatic vulnerability scoring and severity classification
- **Visual Intelligence**: Interactive maps with color-coded risk indicators
- **Threat Hunting**: Location-based and model-based searches
- **Reporting**: Export capabilities for security assessments

**Status**: ✅ **PRODUCTION READY**
**Integration**: ✅ **COMPLETE**
**Testing**: ✅ **PASSED**

---

*Last Updated: December 1, 2024*
*Version: 1.0.0*
