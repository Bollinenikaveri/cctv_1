# CCTV Network Scanning & Vulnerability Analysis Guide

## Overview

This system now includes comprehensive CCTV device scanning and vulnerability analysis with real CVE data integration from the NVD (National Vulnerability Database) API.

## Key Features

### 1. Single IP Address Scanning
- Scan a specific IP address for CCTV devices
- Automatically identify manufacturer, model, and firmware
- Fetch real CVE vulnerabilities from NVD API
- Filter results to show only CCTV devices

### 2. IP Range Scanning
- Scan entire network ranges (e.g., 192.168.1.0/24)
- Concurrent scanning for faster results
- CCTV device detection and filtering
- Comprehensive vulnerability assessment

### 3. Real CVE Integration
- Fetches real vulnerability data from https://services.nvd.nist.gov/rest/json/cves/2.0
- Supports major CCTV manufacturers:
  - Hikvision
  - Dahua
  - Axis
  - Vivotek
  - Foscam
  - Panasonic
  - Sony
  - Bosch
  - CP Plus
- CVSS score calculation
- Severity rating (CRITICAL, HIGH, MEDIUM, LOW)

### 4. Custom Dataset Upload
- Upload vulnerability datasets in JSON or CSV format
- Integrate custom vulnerability data
- Stored for future analysis

## How to Use

### Starting the System

1. **Start the Backend API:**
```powershell
cd C:\Users\kaver\Downloads\cctv_security_system\cctv_security_system
uvicorn backend.main_api:app --reload --host 0.0.0.0 --port 8000
```

2. **Start the Dashboard:**
```powershell
streamlit run dashboard/app.py
```

3. **Open the dashboard in your browser:**
   - URL: http://localhost:8501

### Scanning Options

#### Option 1: Scan Single IP Address

1. In the sidebar, select "Single IP" mode
2. Enter the IP address (e.g., `192.168.1.100`)
3. Check "Fetch Real CVE Data" to get vulnerabilities from NVD API
4. Click "🎯 Scan Single IP"
5. Results will show:
   - Whether it's a CCTV device
   - Manufacturer and model
   - Number of vulnerabilities found
   - Risk score
   - Detailed CVE information

#### Option 2: Scan IP Range

1. In the sidebar, select "IP Range" mode
2. Enter IP range in CIDR notation (e.g., `192.168.1.0/24`)
3. Check "Fetch Real CVE Data" for real vulnerabilities
4. Click "🌐 Scan IP Range"
5. Wait for scan to complete (may take several minutes)
6. Results will show:
   - Total devices found
   - CCTV devices detected
   - Vulnerability analysis for each device

#### Option 3: Upload Custom Dataset

1. Prepare your vulnerability dataset in JSON or CSV format
2. In the sidebar, click "Upload Vulnerability Dataset"
3. Select your file
4. Click "📤 Upload Dataset"
5. System will process and store the data

### Understanding Results

#### Main Dashboard Sections

**1. CCTV Devices Detected**
- Lists all discovered CCTV devices
- Shows device distribution by manufacturer
- Displays IP, model, firmware, location

**2. Vulnerability Analysis**

- **Overview Tab:**
  - Total vulnerabilities count
  - Risk distribution (Critical, High, Medium, Low)
  - Visual charts

- **By Device Tab:**
  - Detailed vulnerability list for each device
  - Color-coded risk levels:
    - 🔴 Critical (80+)
    - 🟠 High (60-79)
    - 🟡 Medium (40-59)
    - 🟢 Low (<40)
  - Security flags:
    - 📹 RTSP Exposed
    - 🔑 Default Credentials Risk
    - ⚠️ Outdated Firmware
    - 🔓 HTTP Only

- **Critical CVEs Tab:**
  - Shows only CVE vulnerabilities
  - Lists CVE IDs with descriptions
  - Helps prioritize patching

**3. ML Risk Predictions**
- Machine learning-based risk assessment
- Predicted risk levels
- Breach probability scores

## API Endpoints

### Scan Single IP
```http
POST /scan/single-ip
Content-Type: application/json

{
  "ip_address": "192.168.1.100",
  "use_cve_api": true
}
```

### Scan IP Range
```http
POST /scan/ip-range
Content-Type: application/json

{
  "ip_range": "192.168.1.0/24",
  "use_cve_api": true
}
```

### Upload Dataset
```http
POST /upload/vulnerability-dataset
Content-Type: multipart/form-data

file: <your_dataset.json or .csv>
```

## CVE Data Format

The system fetches CVE data from NVD API and caches it locally for performance. Each CVE includes:

- **CVE ID**: Official CVE identifier (e.g., CVE-2021-36260)
- **Description**: Vulnerability description
- **CVSS Score**: 0-10 severity score
- **Severity**: CRITICAL, HIGH, MEDIUM, LOW
- **Published Date**: When the CVE was published
- **References**: Links to more information

## Dataset Upload Format

### JSON Format
```json
[
  {
    "cve_id": "CVE-2021-36260",
    "description": "Vulnerability description",
    "cvss_score": 9.8,
    "severity": "CRITICAL",
    "vendor": "Hikvision",
    "product": "IP Camera"
  }
]
```

### CSV Format
```csv
cve_id,description,cvss_score,severity,vendor,product
CVE-2021-36260,"Vulnerability description",9.8,CRITICAL,Hikvision,IP Camera
```

## Detected CCTV Ports

The scanner checks these common CCTV ports:
- 80, 81: HTTP Web Interface
- 554: RTSP Streaming
- 8000, 8080, 8081, 8888: DVR/Camera Web Interface
- 37777: Dahua DVR
- 34567: Hikvision SADP
- 9000: DVR Control
- 6036: Webcam/IP Camera
- 5000: Camera Service

## Best Practices

1. **Network Scanning:**
   - Start with a small IP range for testing
   - Use single IP scan for specific devices
   - Enable CVE API for production scans

2. **Performance:**
   - CVE data is cached for 24 hours
   - Large network scans may take time
   - Scanner limits to 1024 hosts per range

3. **Security:**
   - Only scan networks you have permission to scan
   - Review vulnerabilities regularly
   - Prioritize CRITICAL and HIGH severity issues

4. **Rate Limiting:**
   - NVD API without key: 5 requests per 30 seconds
   - With API key: 50 requests per 30 seconds
   - To add API key: Modify `scanner/cve_fetcher.py`

## Troubleshooting

**No devices found:**
- Verify IP address/range is correct
- Check network connectivity
- Ensure devices have CCTV ports open

**CVE fetch fails:**
- Check internet connection
- NVD API may be rate-limited
- Try again after a few minutes
- Check cache directory: `scanner/cve_cache/`

**Scan timeout:**
- Reduce IP range size
- Increase timeout in settings
- Check firewall settings

## Advanced Configuration

### Custom CVE API Key

To increase NVD API rate limits, add your API key in `scanner/cve_fetcher.py`:

```python
fetcher = CVEFetcher(api_key="your_nvd_api_key_here")
```

Get an API key from: https://nvd.nist.gov/developers/request-an-api-key

### Adjust Scan Timeout

Modify in `scanner/network_scanner.py`:

```python
scanner = NetworkScanner(timeout=5, max_workers=50)  # Increase timeout and reduce workers
```

## Support

For issues or questions:
1. Check the logs in the terminal
2. Review scan results JSON files
3. Verify backend API is running
4. Check CVE cache directory

## Future Enhancements

- [ ] GeoIP location mapping
- [ ] Automated remediation suggestions
- [ ] Email alerts for critical vulnerabilities
- [ ] Integration with SIEM systems
- [ ] Custom CVE database support
