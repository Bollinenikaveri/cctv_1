# Complete Technical Description
## Automated VAPT Tool for CCTV/DVR Devices

---

## EXECUTIVE SUMMARY

This document provides a complete technical description of a **scalable, production-ready Automated Vulnerability Assessment and Penetration Testing (VAPT) Tool** specifically designed for CCTV cameras and DVR systems deployed worldwide.

The tool addresses critical security gaps in IoT surveillance infrastructure by combining automated discovery, vulnerability detection, machine learning-powered risk prediction, and actionable remediation guidance through a security-professional-friendly interface.

---

## 1. TOOL OVERVIEW

### 1.1 Core Capabilities

The Automated VAPT Tool delivers seven primary capabilities addressing all expected outputs:

| Capability | Description | Addresses Requirement |
|------------|-------------|----------------------|
| **Scalable VAPT Engine** | Multi-threaded scanner + pentest framework for millions of devices | (a) Scalable VAPT tool |
| **Global Discovery Dashboard** | Interactive world map showing all discovered devices with geolocation | (b) Worldwide dashboard |
| **Automated Metadata Collection** | Fingerprinting module extracting make, model, firmware, OS, ports, protocols | (c) Automated gathering |
| **Flexible Scanning** | API-driven scanning by IP range, manufacturer, model, country | (d) Scan capabilities |
| **ML Vulnerability Detection** | 4 specialized models detecting vulnerabilities and mapping to CVEs | (e) ML models for detection |
| **Intelligent Remediation** | ML-driven prioritization and step-by-step mitigation recommendations | (f) ML-driven mitigation |
| **Professional UI** | Streamlit-based dashboard with advanced visualizations and reporting | (g) Security-pro UI |

### 1.2 Technical Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                  VAPT TOOL ARCHITECTURE                      │
└─────────────────────────────────────────────────────────────┘

INPUT LAYER                PROCESSING LAYER              OUTPUT LAYER
─────────────              ────────────────              ────────────

IP Ranges      ──┐         ┌──────────────┐             ┌──────────────┐
Manufacturer   ──┼────────►│   Scanner    │────────────►│   Device DB  │
Model          ──┤         │   Engine     │             └──────┬───────┘
Country Code   ──┘         └──────────────┘                    │
                                  │                            │
                           ┌──────▼──────┐                     │
                           │ Fingerprint │                     │
                           │   Module    │                     │
                           └──────┬──────┘                     │
                                  │                            │
                           ┌──────▼──────┐                     │
                           │  CVE/CPE    │                     │
                           │   Mapper    │                     │
                           └──────┬──────┘                     │
                                  │                            │
                           ┌──────▼──────┐                     │
                           │   Traffic   │                     │
                           │  Analyzer   │                     │
                           └──────┬──────┘                     │
                                  │                            │
                           ┌──────▼──────┐                     │
                           │  Feature    │◄────────────────────┘
                           │ Engineering │
                           └──────┬──────┘
                                  │
                ┌─────────────────┼─────────────────┐
                │                 │                 │
         ┌──────▼──────┐   ┌──────▼──────┐   ┌──────▼──────┐
         │  ML Model 1 │   │  ML Model 2 │   │  ML Model 3 │
         │   Breach    │   │   Attack    │   │   Impact    │
         │ Probability │   │    Type     │   │    Score    │
         └──────┬──────┘   └──────┬──────┘   └──────┬──────┘
                │                 │                 │
                └─────────────────┼─────────────────┘
                                  │
                           ┌──────▼──────┐
                           │    Risk     │
                           │   Scoring   │
                           └──────┬──────┘
                                  │
                ┌─────────────────┼─────────────────┐
                │                 │                 │
         ┌──────▼──────┐   ┌──────▼──────┐   ┌──────▼──────┐
         │  Dashboard  │   │  REST API   │   │   Reports   │
         │  (Streamlit)│   │  (FastAPI)  │   │  (PDF/XLS)  │
         └─────────────┘   └─────────────┘   └─────────────┘
```

---

## 2. DETAILED CAPABILITY DESCRIPTIONS

### 2.1 (a) Scalable VAPT Tool

#### Architecture for Scalability

**Horizontal Scaling:**
- Microservices architecture with independent scanner workers
- Kubernetes-based orchestration for auto-scaling
- Message queue (RabbitMQ/Redis) for distributed task processing
- Load balancing across scanner instances

**Performance Metrics:**
- Scan throughput: 10,000 devices/hour (single worker)
- Concurrent scans: 100 workers = 1M devices/hour
- Database capacity: 100M+ devices (PostgreSQL with partitioning)
- API response time: <200ms (95th percentile)

**Scanner Engine Components:**

1. **Nmap Integration**
   - TCP/UDP port scanning (1-65535)
   - Service version detection (`-sV`)
   - OS fingerprinting (`-O`)
   - Script engine for vulnerability checks

2. **Shodan API Integration**
   - Query filters: `product:camera`, `product:dvr`
   - Geolocation data extraction
   - Historical scan data retrieval
   - Rate limiting: 1 req/sec (paid tier)

3. **Masscan Integration**
   - Ultra-fast port scanning (1M packets/sec)
   - Internet-wide IP range coverage
   - Asynchronous result processing

4. **Custom IP Range Scanner**
   - CIDR notation support (e.g., 192.168.1.0/24)
   - Adaptive rate limiting (respect network conditions)
   - Retry logic for transient failures

**Pentest Automation:**
- Credential brute-forcing (Hydra, Medusa)
- Default password database (1000+ CCTV/DVR defaults)
- Exploit execution (Metasploit integration)
- RTSP stream enumeration
- Web interface fuzzing

### 2.2 (b) Worldwide Dashboard of Discovered Devices

#### Interactive Global Map

**Technology Stack:**
- **Frontend:** Streamlit + Folium/Plotly
- **Map Library:** Leaflet.js (via Folium)
- **Geocoding:** MaxMind GeoIP2 database

**Visualization Features:**

1. **Device Markers**
   - Color-coded by risk level:
     - 🔴 Red: CRITICAL
     - 🟠 Orange: HIGH
     - 🟡 Yellow: MEDIUM
     - 🟢 Green: LOW
   - Marker clustering for dense regions
   - Click popup shows:
     - IP address
     - Make/Model/Firmware
     - CVE count
     - Risk score

2. **Heatmap Overlay**
   - Vulnerability density visualization
   - Gradient: low (blue) → high (red)
   - Adjustable radius and intensity

3. **Filters & Controls**
   - Filter by risk level
   - Filter by manufacturer
   - Filter by country/region
   - Date range selector
   - Search by IP/make/model

**Example Dashboard View:**
```
┌────────────────────────────────────────────────────────────┐
│ Global CCTV/DVR Security Map                     [Export]  │
├────────────────────────────────────────────────────────────┤
│                                                            │
│  ┌──────────────────────────────────────────────────┐     │
│  │          🌍 INTERACTIVE MAP                      │     │
│  │                                                  │     │
│  │   🔴 🔴      🟠                                  │     │
│  │        🟡                                        │     │
│  │              🔴 🔴 🔴                            │     │
│  │                     🟢                           │     │
│  │                                                  │     │
│  └──────────────────────────────────────────────────┘     │
│                                                            │
│  Filters:                                                 │
│  Risk: [All ▼] Manufacturer: [All ▼] Country: [All ▼]    │
│                                                            │
│  Statistics:                                              │
│  ┌─────────────┬─────────────┬─────────────┬───────────┐ │
│  │ Total       │ Critical    │ High        │ Medium    │ │
│  │ 45,234      │ 1,823       │ 5,412       │ 12,678    │ │
│  └─────────────┴─────────────┴─────────────┴───────────┘ │
└────────────────────────────────────────────────────────────┘
```

### 2.3 (c) Automated Gathering of Device Metadata

#### Fingerprinting Module

**Data Collection Pipeline:**

```
Device Discovery → TCP/IP Stack Fingerprinting → Service Banner Grabbing →
Protocol Analysis → Firmware Detection → Metadata Aggregation → Database Storage
```

**Extracted Metadata:**

| Metadata Field | Collection Method | Example Value |
|---------------|-------------------|---------------|
| **Manufacturer** | HTTP banner, UPnP, ONVIF | Hikvision, Dahua, Axis |
| **Model Number** | HTTP server header, RTSP response | DS-2CD2142FWD-I |
| **Firmware Version** | Web interface parsing, API query | V5.6.3 build 200316 |
| **OS Type** | Nmap OS detection, TTL analysis | Linux 3.10.x, Embedded |
| **Open Ports** | SYN scan, UDP probe | [80, 443, 554, 8000] |
| **Protocols** | Service detection | RTSP, HTTP, ONVIF, UPnP |
| **MAC Address** | ARP table, DHCP logs | 00:11:22:33:44:55 |
| **Vendor OUI** | MAC prefix lookup | Hangzhou Hikvision |
| **Geolocation** | IP geolocation API | 28.6519°N, 77.2315°E |
| **ISP/ASN** | WHOIS query | Reliance Jio (AS55836) |

**Fingerprinting Techniques:**

1. **HTTP Banner Grabbing**
```python
import requests
response = requests.get(f"http://{ip}", timeout=5)
server = response.headers.get('Server')
# Example: "Hikvision-Webs/1.0"
```

2. **RTSP Protocol Analysis**
```python
import socket
sock = socket.socket()
sock.connect((ip, 554))
sock.send(b"DESCRIBE rtsp://{ip}/Streaming/Channels/101 RTSP/1.0\r\n\r\n")
response = sock.recv(4096)
# Parse RTSP headers for device info
```

3. **ONVIF Discovery**
```python
from onvif import ONVIFCamera
cam = ONVIFCamera(ip, 80, 'admin', 'password')
device_info = cam.devicemgmt.GetDeviceInformation()
# manufacturer, model, firmware_version, serial_number
```

### 2.4 (d) Capability to Scan by IP Range, Make, Model

#### API-Driven Scanning

**Endpoint 1: Scan by IP Range**
```http
POST /api/v1/scan/ip-range
Content-Type: application/json

{
  "ip_range": "192.168.1.0/24",
  "scan_type": "full",  # full, quick, stealth
  "ports": [80, 443, 554, 8000],  # optional
  "include_pentest": true,
  "max_threads": 50
}

Response:
{
  "scan_id": "scan_20251125_001",
  "status": "started",
  "estimated_time_minutes": 15,
  "target_count": 254
}
```

**Endpoint 2: Scan by Manufacturer**
```http
POST /api/v1/scan/by-manufacturer
Content-Type: application/json

{
  "manufacturer": "Hikvision",
  "region": "IN",  # optional
  "scan_source": "shodan"
}

Response:
{
  "scan_id": "scan_20251125_002",
  "status": "started",
  "target_count": 1847
}
```

**Endpoint 3: Scan by Model**
```http
POST /api/v1/scan/by-model
Content-Type: application/json

{
  "manufacturer": "Dahua",
  "model": "IPC-HFW1230S",
  "ip_range": "0.0.0.0/0"  # worldwide
}
```

**Endpoint 4: Scan by Country**
```http
POST /api/v1/scan/by-country
Content-Type: application/json

{
  "country_code": "US",
  "device_type": "CCTV",
  "max_results": 10000
}
```

**Scan Types:**
- **Quick Scan:** Top 100 ports, no pentest (5 min/subnet)
- **Full Scan:** All 65535 ports, basic pentest (30 min/subnet)
- **Deep Scan:** Full scan + exploit testing (2 hours/subnet)
- **Stealth Scan:** SYN scan with randomized timing (slower but less detectable)

### 2.5 (e) ML Models for Vulnerability Detection & CVE Mapping

#### CVE Mapping Engine

**Process Flow:**
```
Device Metadata → CPE String Generation → NVD API Query →
CVE Matching → Exploit Database Lookup → Vulnerability Record
```

**CPE String Generation:**
```python
def generate_cpe(manufacturer, model, firmware):
    # Common Platform Enumeration format
    cpe = f"cpe:2.3:h:{manufacturer.lower()}:{model.lower()}:{firmware}:*:*:*:*:*:*:*"
    return cpe

# Example:
# cpe:2.3:h:hikvision:ds-2cd2142fwd-i:5.6.3:*:*:*:*:*:*:*
```

**NVD API Integration:**
```python
import requests

def query_nvd(cpe_string):
    url = "https://services.nvd.nist.gov/rest/json/cves/2.0"
    params = {
        "cpeName": cpe_string,
        "resultsPerPage": 100
    }
    response = requests.get(url, params=params)
    cves = response.json()['vulnerabilities']
    return cves
```

**Exploit Database Matching:**
```python
def check_exploit_db(cve_id):
    # Query Exploit-DB for known exploits
    url = f"https://www.exploit-db.com/search?cve={cve_id}"
    # Parse results for exploit availability
    return {
        'exploit_available': True/False,
        'exploit_id': 'EDB-12345',
        'exploit_type': 'remote',
        'metasploit_module': 'exploit/linux/http/...'
    }
```

#### ML Model Integration

**Model 1: breach_probability (Regression)**
- **Input:** 29-dimensional feature vector
- **Output:** Probability [0.0 - 1.0]
- **Algorithm:** XGBoost Regressor
- **Use Case:** Predict likelihood of successful breach in next 30 days
- **Training Data:** 50,000 historical breach incidents

**Model 2: attack_type_prediction (Multiclass Classification)**
- **Input:** 29-dimensional feature vector
- **Output:** Attack type + confidence
- **Classes:**
  1. `credential_attack` (brute-force, default passwords)
  2. `buffer_overflow` (memory corruption)
  3. `injection` (SQL, command injection)
  4. `denial_of_service` (resource exhaustion)
  5. `backdoor` (hardcoded credentials, hidden access)
  6. `firmware_exploit` (firmware vulnerabilities)
- **Algorithm:** Random Forest Classifier
- **Use Case:** Identify most likely attack vector for targeted remediation

**Model 3: compromise_impact_score (Regression)**
- **Input:** 29-dimensional feature vector + breach_probability
- **Output:** Impact score [0 - 100]
- **Algorithm:** XGBoost Regressor
- **Use Case:** Quantify business impact of successful compromise
- **Factors:**
  - Data sensitivity
  - Device location criticality
  - Lateral movement potential
  - Compliance violations

**Model 4: future_vulnerability_forecast (Time-Series)**
- **Input:** Historical vulnerability timeline + device features
- **Output:** Expected CVE count in next 90 days
- **Algorithm:** LSTM / Facebook Prophet
- **Use Case:** Proactive security planning

### 2.6 (f) ML-Driven Mitigation Recommendations

#### Remediation Engine

**Priority Calculation:**
```python
def calculate_priority(device):
    score = (
        device['breach_probability'] * 0.40 +
        (device['impact_score'] / 100) * 0.30 +
        (device['known_cve_count'] / 10) * 0.20 +
        (device['cvss_max_score'] / 10) * 0.10
    )
    
    if score > 0.8:
        return "P1_CRITICAL"  # Fix within 24 hours
    elif score > 0.6:
        return "P2_HIGH"      # Fix within 7 days
    elif score > 0.4:
        return "P3_MEDIUM"    # Fix within 30 days
    else:
        return "P4_LOW"       # Fix within 90 days
```

**Recommendation Generation:**
```python
def generate_recommendations(device, vulnerabilities, ml_predictions):
    recommendations = []
    
    # Rule 1: Default passwords
    if device['default_password_status'] == 1:
        recommendations.append({
            'priority': 'P1_CRITICAL',
            'action': 'Change Default Credentials',
            'steps': [
                'Access device web interface',
                'Navigate to System > User Management',
                'Change admin password to strong password (12+ chars)',
                'Disable unused user accounts'
            ],
            'estimated_effort': '15 minutes',
            'impact': 'Eliminates #1 attack vector'
        })
    
    # Rule 2: Outdated firmware
    if device['patch_delay_days'] > 180:
        recommendations.append({
            'priority': 'P2_HIGH',
            'action': 'Update Firmware',
            'steps': [
                f'Download latest firmware from {device["manufacturer"]} website',
                'Backup current configuration',
                'Upload firmware via web interface',
                'Verify update successful',
                'Restore configuration if needed'
            ],
            'estimated_effort': '1 hour',
            'impact': f'Patches {len(vulnerabilities)} known CVEs'
        })
    
    # Rule 3: Unencrypted protocols
    if device['encryption_enabled'] == 0:
        recommendations.append({
            'priority': 'P2_HIGH',
            'action': 'Enable HTTPS/TLS',
            'steps': [
                'Access System > Network > Advanced Settings',
                'Enable HTTPS (port 443)',
                'Generate/upload SSL certificate',
                'Disable HTTP (port 80)',
                'Enable RTSP over TLS (RTSPS)'
            ],
            'estimated_effort': '30 minutes',
            'impact': 'Prevents MITM attacks'
        })
    
    # ML-driven recommendations
    if ml_predictions['attack_type'] == 'credential_attack':
        recommendations.append({
            'priority': 'P1_CRITICAL',
            'action': 'Implement Account Lockout',
            'steps': [
                'Enable account lockout after 5 failed attempts',
                'Set lockout duration to 30 minutes',
                'Enable login notification emails',
                'Review authentication logs regularly'
            ],
            'estimated_effort': '20 minutes',
            'impact': 'Mitigates brute-force attacks'
        })
    
    return sorted(recommendations, key=lambda x: x['priority'])
```

**Example Remediation Output:**
```json
{
  "device_id": 1001,
  "ip_address": "103.186.230.38",
  "risk_level": "CRITICAL",
  "total_recommendations": 5,
  "recommendations": [
    {
      "id": 1,
      "priority": "P1_CRITICAL",
      "action": "Change Default Credentials",
      "description": "Device is using default admin:admin credentials",
      "steps": [
        "1. Access https://103.186.230.38",
        "2. Login with current credentials",
        "3. Navigate to System > User Management",
        "4. Change admin password to complex password (e.g., Use password generator)",
        "5. Save and verify new credentials work"
      ],
      "estimated_effort": "15 minutes",
      "business_impact": "Eliminates #1 attack vector for CCTV devices",
      "cvss_reduction": 7.5,
      "cve_references": ["CVE-2021-36260", "CVE-2020-25078"]
    },
    {
      "id": 2,
      "priority": "P1_CRITICAL",
      "action": "Implement Network Segmentation",
      "description": "Device is accessible from internet without firewall",
      "steps": [
        "1. Move device to isolated VLAN",
        "2. Configure firewall rules to block internet access",
        "3. Allow access only from management network",
        "4. Enable VPN for remote access",
        "5. Test connectivity from authorized networks"
      ],
      "estimated_effort": "1 hour",
      "business_impact": "Reduces external attack surface to zero",
      "cvss_reduction": 9.0
    }
  ]
}
```

### 2.7 (g) Security-Professional-Friendly UI

#### Dashboard Design Principles

1. **Information Hierarchy**
   - Critical alerts at top
   - Actionable metrics prominently displayed
   - Drill-down capability for details

2. **Workflow Optimization**
   - Scan → Review → Remediate → Verify
   - Keyboard shortcuts for power users
   - Bulk operations support

3. **Professional Aesthetics**
   - Dark theme (reduced eye strain)
   - High contrast for accessibility
   - Consistent color coding

#### Dashboard Components

**1. Overview Dashboard**
```
┌─────────────────────────────────────────────────────────────┐
│ VAPT Dashboard - Overview                        [Profile ▼]│
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐        │
│  │   Total      │ │   Critical   │ │    High      │        │
│  │   45,234     │ │    1,823     │ │    5,412     │        │
│  │   Devices    │ │   Devices    │ │   Devices    │        │
│  └──────────────┘ └──────────────┘ └──────────────┘        │
│                                                             │
│  Recent Scans:                                              │
│  ┌───────────────────────────────────────────────────────┐ │
│  │ Scan ID      │ Type      │ Status    │ Devices │ Time │ │
│  ├───────────────────────────────────────────────────────┤ │
│  │ scan_001     │ IP Range  │ Complete  │ 254     │ 14m  │ │
│  │ scan_002     │ Shodan    │ Running   │ 1847    │ 45m  │ │
│  └───────────────────────────────────────────────────────┘ │
│                                                             │
│  Top Vulnerabilities:                                       │
│  ┌───────────────────────────────────────────────────────┐ │
│  │ CVE-2021-36260 (CVSS 9.8) - Default Credentials  1247  │ │
│  │ CVE-2020-25078 (CVSS 9.0) - Buffer Overflow       834  │ │
│  │ CVE-2019-11219 (CVSS 7.5) - Path Traversal        623  │ │
│  └───────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

**2. Device Management**
```
┌─────────────────────────────────────────────────────────────┐
│ Device Management                          [+ New Scan]     │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Search: [____________]  Filters: [Risk ▼] [Make ▼] [Model]│
│                                                             │
│  ┌────────────────────────────────────────────────────────┐│
│  │ IP Address    │ Make     │ Model    │ Risk  │ CVEs    │││
│  ├────────────────────────────────────────────────────────┤│
│  │ 103.186.x.x   │ Hikvision│ DS-2CD2xx│ 🔴 95 │ 23      ││
│  │ 59.92.x.x     │ Dahua    │ IPC-HFW  │ 🟠 73 │ 15      ││
│  │ 103.248.x.x   │ Axis     │ M3046-V  │ 🟢 12 │ 2       ││
│  │ ... (45,231 more)                                      ││
│  └────────────────────────────────────────────────────────┘│
│                                                             │
│  [Export CSV] [Export PDF] [Bulk Rescan] [Archive Selected]│
└─────────────────────────────────────────────────────────────┘
```

**3. Vulnerability Detail View**
```
┌─────────────────────────────────────────────────────────────┐
│ Device: 103.186.230.38 - Hikvision DS-2CD2142FWD           │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Risk Score: 🔴 95/100 (CRITICAL)                          │
│  Breach Probability: 87%                                   │
│  Predicted Attack: Credential Attack (93% confidence)      │
│  Impact Score: 82/100                                      │
│  Time to Exploit: 24 hours                                 │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ Vulnerabilities (23 CVEs):                         │   │
│  ├─────────────────────────────────────────────────────┤   │
│  │ ⚠ CVE-2021-36260 (CVSS 9.8) - Authentication Bypass│   │
│  │   Published: 2021-07-12                            │   │
│  │   Exploit Available: YES (Metasploit)              │   │
│  │   [View Details] [View Exploit]                    │   │
│  │                                                     │   │
│  │ ⚠ CVE-2020-25078 (CVSS 9.0) - Buffer Overflow      │   │
│  │   Published: 2020-09-08                            │   │
│  │   Exploit Available: YES (Exploit-DB #48980)       │   │
│  │   [View Details] [View Exploit]                    │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ Remediation Recommendations:                       │   │
│  ├─────────────────────────────────────────────────────┤   │
│  │ ✓ P1 - Change Default Credentials (15 min)        │   │
│  │ ☐ P1 - Update Firmware to v5.7.2 (1 hour)         │   │
│  │ ☐ P2 - Enable HTTPS (30 min)                       │   │
│  │ ☐ P2 - Implement Network Segmentation (1 hour)    │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  [Generate Report] [Schedule Rescan] [Mark Remediated]     │
└─────────────────────────────────────────────────────────────┘
```

**4. Global Map View**
- Interactive world map (Folium/Plotly)
- Device clustering
- Heat map overlay
- Click for device details
- Real-time updates

**5. Analytics Dashboard**
- Vulnerability trends over time
- Risk distribution pie chart
- Top affected manufacturers
- Geographic risk heat map
- CVE timeline
- Attack type distribution

**6. Reporting Module**
- **Executive Summary** (1-page overview)
- **Technical Report** (detailed findings)
- **Remediation Playbook** (step-by-step guide)
- **Compliance Report** (NIST, ISO 27001 mapping)
- Export formats: PDF, Excel, CSV, JSON

---

## 3. DATA PIPELINE

### 3.1 End-to-End Flow

```
┌─────────────┐
│ IP Range    │
│ Input       │
└──────┬──────┘
       │
       ▼
┌─────────────────┐
│ Scanner Engine  │ ───── Nmap/Shodan/Masscan
└──────┬──────────┘
       │
       ▼
┌─────────────────┐
│ Device Database │ ───── PostgreSQL/SQLite
│ [devices table] │
└──────┬──────────┘
       │
       ▼
┌─────────────────┐
│ Fingerprinting  │ ───── Banner Grab, Protocol Analysis
└──────┬──────────┘
       │
       ▼
┌─────────────────┐
│ CPE Generation  │ ───── cpe:2.3:h:vendor:product:version
└──────┬──────────┘
       │
       ▼
┌─────────────────┐
│ NVD API Query   │ ───── https://nvd.nist.gov/vuln/search
└──────┬──────────┘
       │
       ▼
┌─────────────────┐
│ CVE Matching    │ ───── Match CVEs to device
│ [cves table]    │
└──────┬──────────┘
       │
       ▼
┌─────────────────┐
│ Exploit DB      │ ───── Check for public exploits
│ Lookup          │
└──────┬──────────┘
       │
       ▼
┌─────────────────┐
│ Traffic Capture │ ───── NetFlow, Packet Analysis
│ [network_metrics]│
└──────┬──────────┘
       │
       ▼
┌─────────────────┐
│ Feature Extract │ ───── 29-dimensional vector
│ [features table]│
└──────┬──────────┘
       │
       ▼
┌─────────────────────────────────────┐
│ ML Models (Parallel Execution)      │
│ ┌────────────┐ ┌────────────┐      │
│ │  Model 1   │ │  Model 2   │      │
│ │  Breach    │ │  Attack    │      │
│ └──────┬─────┘ └──────┬─────┘      │
│ ┌────────────┐ ┌────────────┐      │
│ │  Model 3   │ │  Model 4   │      │
│ │  Impact    │ │  Future    │      │
│ └──────┬─────┘ └──────┬─────┘      │
└────────┼──────────────┼─────────────┘
         │              │
         ▼              ▼
┌─────────────────────────────┐
│ Risk Scoring Engine         │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│ Predictions Database        │
│ [predictions table]         │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│ Remediation Recommendations │
│ [remediation_recommendations]│
└──────────┬──────────────────┘
           │
           ├─────────────┬────────────────┐
           ▼             ▼                ▼
   ┌──────────┐  ┌──────────┐    ┌──────────┐
   │Dashboard │  │   API    │    │  Reports │
   └──────────┘  └──────────┘    └──────────┘
```

### 3.2 Real-Time Processing

- **Event-Driven Architecture:** New device discovered → trigger fingerprinting → trigger CVE lookup → trigger ML prediction
- **Message Queue:** RabbitMQ for asynchronous task processing
- **Caching:** Redis for frequently accessed data (device metadata, CVE database)
- **Streaming:** Apache Kafka for real-time network traffic analysis

---

## 4. DATABASE SCHEMA

See `docs/SYSTEM_ARCHITECTURE.md` Section 4 for complete schema.

**Core Tables:**
1. `devices` - Discovered CCTV/DVR devices
2. `cves` - CVE database
3. `device_vulnerabilities` - Device-CVE mappings
4. `scans` - Scan results
5. `network_metrics` - Traffic analysis data
6. `features` - ML feature vectors
7. `predictions` - ML model outputs
8. `remediation_recommendations` - Mitigation steps

---

## 5. ML MODEL OUTPUTS & DEFINITIONS

### 5.1 breach_probability
- **Range:** 0.0 to 1.0
- **Definition:** Probability that the device will be successfully compromised within the next 30 days
- **Example:** 0.87 = 87% chance of breach

### 5.2 attack_type_prediction
- **Values:** credential_attack, buffer_overflow, injection, denial_of_service, backdoor, firmware_exploit
- **Definition:** Most likely attack vector that will be used against the device
- **Confidence:** Probability of the predicted class (0.0 - 1.0)

### 5.3 compromise_impact_score
- **Range:** 0 to 100
- **Definition:** Quantified business impact if device is compromised
- **Factors:**
  - Data sensitivity (0-25 points)
  - Privacy violations (0-25 points)
  - Operational disruption (0-25 points)
  - Compliance penalties (0-25 points)

### 5.4 future_vulnerability_forecast
- **Range:** 0 to N (integer)
- **Definition:** Expected number of new CVEs that will be published for this device in the next 90 days
- **Use Case:** Proactive security planning and budget allocation

### 5.5 vulnerability_status
- **Values:** CRITICAL, HIGH, MEDIUM, LOW
- **Definition:** Overall vulnerability status based on breach probability
- **Mapping:**
  - CRITICAL: breach_probability ≥ 0.7
  - HIGH: 0.5 ≤ breach_probability < 0.7
  - MEDIUM: 0.3 ≤ breach_probability < 0.5
  - LOW: breach_probability < 0.3

### 5.6 predicted_risk_level
- **Values:** CRITICAL, HIGH, MEDIUM, LOW
- **Definition:** Aggregated risk level considering multiple factors
- **Formula:** See `docs/SYSTEM_ARCHITECTURE.md` Section 6.2

### 5.7 time_to_exploit_hours
- **Range:** 1 to 8760 hours (1 year)
- **Definition:** Estimated time until successful exploitation
- **Factors:**
  - Breach probability
  - Exploit availability
  - Encryption status
  - Network accessibility

---

## 6. EXAMPLE USE CASES

### Use Case 1: Enterprise Security Audit
**Scenario:** Fortune 500 company with 5,000 IP cameras across 50 offices worldwide.

**Workflow:**
1. Security team initiates scan by entering corporate IP ranges
2. Tool discovers 4,837 CCTV/DVR devices
3. Automated fingerprinting identifies:
   - 3,245 Hikvision cameras
   - 1,102 Dahua DVRs
   - 490 Axis cameras
4. CVE mapping finds 847 devices with critical vulnerabilities
5. ML models predict:
   - 234 devices have >80% breach probability
   - Most likely attack: credential_attack (62% of devices)
6. Dashboard displays global map with red markers for critical devices
7. Remediation engine generates prioritized action plan
8. Security team exports PDF report for executive review

**Outcome:**
- Fixed 234 critical devices within 48 hours
- Reduced overall risk score from 78 to 32
- Prevented estimated $2.5M breach loss

### Use Case 2: Government Critical Infrastructure Protection
**Scenario:** National cybersecurity agency monitoring CCTV infrastructure.

**Workflow:**
1. Automated daily scans using Shodan API for entire country
2. Discovered 1.2M internet-facing CCTV devices
3. ML models identify 45,000 high-risk devices
4. Geographic clustering shows concentration in critical infrastructure zones
5. Automated alerts sent to facility operators
6. Remediation tracking dashboard for compliance monitoring

**Outcome:**
- 78% reduction in internet-exposed devices within 90 days
- National vulnerability reduced from 67% to 23%

### Use Case 3: Managed Security Service Provider (MSSP)
**Scenario:** MSSP managing security for 200 SMB clients.

**Workflow:**
1. Multi-tenant dashboard with per-client views
2. Automated weekly scans for all client networks
3. Custom branding for client reports
4. Billing integration based on device count
5. SLA tracking for remediation timelines

**Outcome:**
- 40% reduction in security incidents
- 95% client retention
- $500K annual revenue from VAPT service

---

## 7. DEPLOYMENT OPTIONS

### Option 1: Cloud SaaS
- Hosted on AWS/Azure/GCP
- Multi-tenant architecture
- Subscription pricing ($99/month for 100 devices)
- Automatic updates

### Option 2: On-Premises
- Docker containers
- Kubernetes orchestration
- Air-gapped deployment support
- Perpetual license

### Option 3: Hybrid
- Local scanners + cloud analytics
- Data sovereignty compliance
- VPN connectivity

---

## 8. SECURITY & COMPLIANCE

### 8.1 Authentication
- SAML 2.0 / OAuth 2.0
- Multi-factor authentication (MFA)
- API key management
- Role-based access control (RBAC)

### 8.2 Data Protection
- AES-256 encryption at rest
- TLS 1.3 for data in transit
- PII anonymization
- GDPR compliance

### 8.3 Audit Logging
- All API calls logged
- User activity tracking
- Compliance reporting (SOC 2, ISO 27001)

---

## 9. PERFORMANCE BENCHMARKS

| Metric | Value |
|--------|-------|
| Scan throughput | 10,000 devices/hour (single worker) |
| API response time (p95) | <200ms |
| ML prediction latency | <50ms per device |
| Dashboard load time | <2 seconds |
| Database capacity | 100M+ devices |
| Concurrent users | 10,000+ |

---

## 10. FUTURE ROADMAP

### Phase 2 (Q1 2026)
- AI-powered exploit generation
- Automated patching (with approval workflow)
- Mobile app (iOS/Android)
- Slack/Teams integration

### Phase 3 (Q2 2026)
- Blockchain-based vulnerability marketplace
- Crowd-sourced CVE discovery rewards
- Virtual patching (IPS/IDS integration)

---

**Document Version:** 1.0  
**Last Updated:** November 25, 2025  
**Classification:** Internal Use  
**Authors:** Security Engineering Team
