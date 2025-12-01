# 🔍 Real Network Scanning Guide

## Overview
Your VAPT Framework now includes **real network scanning** capabilities to discover and assess CCTV/DVR devices on your network.

## ⚡ Quick Start

### 1. Start the Backend
```powershell
cd c:\Users\kaver\Downloads\cctv_security_system\cctv_security_system
python -m uvicorn backend.main_api:app --host 127.0.0.1 --port 8000 --reload
```

### 2. Start the Dashboard
```powershell
python -m streamlit run dashboard\app_exclusive.py
```

### 3. Access Dashboard
Open browser: http://localhost:8502

---

## 🎯 How to Use Real Network Scanning

### Option 1: Dashboard (Recommended)

1. **Open Dashboard** at http://localhost:8502
2. **Go to Sidebar** → Control Panel → Scanning
3. **Select** "Real Network Scan" from dropdown
4. **Enter IP Range** in CIDR notation:
   - `192.168.1.0/24` - Scans 254 hosts
   - `192.168.1.100/32` - Scans single IP
   - `10.0.0.0/24` - Your local subnet
5. **Click** "🔍 Start Real Network Scan"
6. **Wait** for scan to complete
7. **Review Results** showing:
   - Number of devices found
   - Manufacturer & model
   - Risk scores
   - Vulnerabilities
   - Open ports

### Option 2: API Direct Call

```bash
curl -X POST "http://127.0.0.1:8000/scan/ip-range" \
  -H "Content-Type: application/json" \
  -d '{"ip_range": "192.168.1.0/24"}'
```

### Option 3: Python Script

```python
import requests

response = requests.post(
    "http://127.0.0.1:8000/scan/ip-range",
    json={"ip_range": "192.168.1.0/24"}
)

result = response.json()
print(f"Devices found: {result['devices_found']}")

for device in result['devices']:
    print(f"\nIP: {device['ip']}")
    print(f"Manufacturer: {device['manufacturer']}")
    print(f"Risk Score: {device['risk_score']}")
    print(f"Vulnerabilities: {len(device['vulnerabilities'])}")
```

---

## 🔍 What Gets Scanned

### Ports Checked
- **80, 81** - HTTP Web Interface
- **554** - RTSP Streaming
- **8000, 8080, 8081, 8888** - DVR/NVR Web Interfaces
- **37777** - Dahua DVR
- **34567** - Hikvision SADP
- **9000** - DVR Control
- **5000, 6036** - Camera Services

### Manufacturers Detected
- **Hikvision** - World's largest CCTV manufacturer
- **Dahua** - Second largest manufacturer
- **Axis** - Network camera leader
- **Vivotek** - Taiwan-based manufacturer
- **Foscam** - IP cameras
- **Panasonic, Sony, Bosch** - Enterprise solutions
- **CP Plus** - Indian market leader
- **Generic** - Unbranded devices

### Vulnerabilities Tested

1. **Default Credentials** (CRITICAL - CVE-2021-36260)
   - Tests for admin/admin, admin/12345
   - CVSS: 9.8

2. **Unauthorized Access** (CRITICAL - CVE-2017-7921)
   - Admin panel accessible without auth
   - CVSS: 9.1

3. **RTSP Exposure** (HIGH - CVE-2020-25078)
   - Video streams accessible without password
   - CVSS: 7.5

4. **Outdated Firmware** (HIGH - CVE-2021-33044)
   - Firmware version < 5.0
   - CVSS: 7.8

5. **Command Injection** (CRITICAL - CVE-2017-7995)
   - Web interface vulnerable to OS commands
   - CVSS: 9.8

6. **Directory Traversal** (HIGH - CVE-2020-9497)
   - Access to unauthorized files
   - CVSS: 7.5

7. **Weak Encryption** (MEDIUM - CVE-2014-3566)
   - SSLv3, TLS 1.0 detected
   - CVSS: 5.3

8. **UPnP Enabled** (MEDIUM - CVE-2020-12695)
   - Potential unauthorized access
   - CVSS: 6.5

---

## 📊 Scan Results

### Device Information Collected
- IP Address
- Hostname
- Manufacturer
- Model Number
- Firmware Version
- Device Type (IP Camera / DVR / NVR)
- Open Ports
- MAC Address (if available)
- Geolocation (if available)
- Discovery Timestamp

### Vulnerability Assessment
- List of vulnerabilities found
- CVE identifiers
- CVSS scores
- Severity levels
- Affected ports/services

### Risk Scoring
- **0-30**: LOW Risk (Green 🟢)
- **31-70**: MEDIUM Risk (Yellow 🟡)
- **71-100**: HIGH/CRITICAL Risk (Red 🔴)

Risk calculation:
```
Risk Score = (Average CVSS / 10) × 100
```

---

## 🛡️ Safety & Legal

### ⚠️ Important Warnings

1. **Only scan networks you own or have permission to test**
2. **Unauthorized network scanning is illegal in most countries**
3. **Some devices may log scan attempts**
4. **Scanning can trigger IDS/IPS alerts**
5. **Use responsibly for security assessment only**

### Legal Use Cases
✅ Your home network
✅ Your company network (with permission)
✅ Lab/testing environments
✅ Authorized penetration testing
✅ Security audits with contract

### Illegal Use Cases
❌ Scanning public IP ranges
❌ Scanning without authorization
❌ Using results for malicious purposes
❌ Scanning competitor networks
❌ Unauthorized access attempts

---

## 🔧 Advanced Usage

### Scan by Manufacturer

```bash
curl -X POST "http://127.0.0.1:8000/scan/by-manufacturer" \
  -H "Content-Type: application/json" \
  -d '{
    "manufacturer": "Hikvision",
    "ip_range": "192.168.1.0/24"
  }'
```

Dashboard:
1. Select "Manufacturer" scan type
2. Enter manufacturer name (e.g., "Hikvision", "Dahua")
3. Enter IP range
4. Click scan

### Customize Scan Settings

Edit `scanner/network_scanner.py`:

```python
# Change timeout (default: 2 seconds)
scanner = NetworkScanner(timeout=3, max_workers=100)

# Change max concurrent threads (default: 100)
scanner = NetworkScanner(timeout=2, max_workers=50)

# Limit IP range size (default: 1024)
if network.num_addresses > 2048:
    hosts = list(network.hosts())[:2048]
```

---

## 📈 Performance

### Scan Speed
- **Single IP**: ~2 seconds
- **/24 subnet (254 hosts)**: ~30-60 seconds
- **/16 subnet**: Limited to first 1024 hosts

### Optimizations
- Concurrent scanning (100 threads default)
- Socket timeout: 2 seconds
- Port-specific checks
- Early termination if no CCTV ports

---

## 🐛 Troubleshooting

### Issue: No devices found

**Possible Causes:**
- Wrong IP range
- No CCTV devices on network
- Firewall blocking scans
- Devices not responding

**Solutions:**
1. Verify IP range is correct
2. Try smaller range (single IP)
3. Check firewall settings
4. Increase timeout in code

### Issue: Scan takes too long

**Solutions:**
1. Reduce IP range size
2. Decrease max_workers
3. Increase timeout
4. Use manufacturer-specific scan

### Issue: Permission denied

**Solutions:**
1. Run with admin privileges (Windows: Run as Administrator)
2. Check firewall allows outbound connections
3. Verify network access

### Issue: False positives

**Explanation:**
Some vulnerability checks are heuristic-based and may show false positives. Always verify findings manually.

---

## 📋 Example Output

```json
{
  "status": "success",
  "message": "Scan completed for 192.168.1.0/24",
  "devices_found": 3,
  "devices": [
    {
      "ip": "192.168.1.100",
      "hostname": "ipcam-living-room",
      "manufacturer": "HIKVISION",
      "model": "DS-2CD2142FWD",
      "firmware": "V5.5.0",
      "device_type": "IP Camera",
      "open_ports": [
        {"port": 80, "service": "HTTP Web Interface", "protocol": "tcp"},
        {"port": 554, "service": "RTSP Streaming", "protocol": "tcp"}
      ],
      "vulnerabilities": [
        {
          "severity": "HIGH",
          "cvss": 7.5,
          "description": "RTSP stream accessible without authentication",
          "cve": "CVE-2020-25078",
          "affected_port": 554
        }
      ],
      "risk_score": 75.0,
      "discovered_at": "2025-11-25T22:30:15"
    }
  ]
}
```

---

## 🚀 Next Steps After Scanning

1. **View Results** in Dashboard Global Map tab
2. **Analyze Vulnerabilities** in Vulnerabilities tab
3. **Run ML Predictions** to assess breach probability
4. **Generate Remediation Plan** in Remediation tab
5. **Export Report** for documentation
6. **Fix High-Risk Issues** following recommendations

---

## 📞 Support

For issues or questions:
1. Check `README_COMPREHENSIVE.md`
2. Review `docs/SYSTEM_ARCHITECTURE.md`
3. Check API docs: http://127.0.0.1:8000/docs
4. Review scan logs in terminal

---

**Version:** 2.0  
**Last Updated:** November 25, 2025  
**Status:** Production Ready
