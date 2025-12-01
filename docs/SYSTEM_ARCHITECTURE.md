# Automated VAPT Framework for CCTV/DVR Devices
## Complete System Architecture

---

## 1. EXECUTIVE SUMMARY

This is a scalable, ML-driven Automated Vulnerability Assessment and Penetration Testing (VAPT) Framework designed specifically for CCTV cameras and DVR systems worldwide. The framework provides:

- **Automated device discovery** across IP ranges, geographies, and manufacturers
- **Real-time vulnerability detection** with CVE mapping
- **ML-powered risk prediction** using 4 specialized models
- **Global visualization dashboard** with interactive maps
- **Security-professional-grade** reporting and remediation guidance

---

## 2. SYSTEM ARCHITECTURE OVERVIEW

```
┌─────────────────────────────────────────────────────────────────────┐
│                    AUTOMATED VAPT FRAMEWORK                          │
└─────────────────────────────────────────────────────────────────────┘

┌──────────────────────┐
│   LAYER 1: DISCOVERY │
└──────────────────────┘
┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐
│   Nmap     │  │   Shodan   │  │  IP Range  │  │  Masscan   │
│  Scanner   │  │    API     │  │  Scanner   │  │  Engine    │
└─────┬──────┘  └─────┬──────┘  └─────┬──────┘  └─────┬──────┘
      │               │               │               │
      └───────────────┴───────────────┴───────────────┘
                          │
                    ┌─────▼─────┐
                    │  Device   │
                    │ Inventory │
                    └─────┬─────┘
                          │
┌──────────────────────┐  │
│ LAYER 2: FINGERPRINT │  │
└──────────────────────┘  │
┌────────────┐  ┌────────▼────┐  ┌────────────┐
│   Banner   │  │  Protocol   │  │  Service   │
│  Grabbing  │  │  Analysis   │  │ Detection  │
└─────┬──────┘  └─────┬───────┘  └─────┬──────┘
      │               │                │
      │  ┌────────────▼────────────┐   │
      └─►│ Make | Model | Firmware │◄──┘
         │  OS  | Ports | Protocols│
         └────────────┬─────────────┘
                      │
┌──────────────────────┐  │
│  LAYER 3: CVE ENGINE │  │
└──────────────────────┘  │
┌────────────┐  ┌────────▼────┐  ┌────────────┐
│    NVD     │  │ CVE/CPE DB  │  │  Exploit   │
│  API Feed  │  │  Matching   │  │  Database  │
└─────┬──────┘  └─────┬───────┘  └─────┬──────┘
      │               │                │
      └───────────────┴────────────────┘
                      │
              ┌───────▼────────┐
              │ CVE Mappings   │
              │ + Exploit Info │
              └───────┬────────┘
                      │
┌──────────────────────┐  │
│ LAYER 4: TRAFFIC     │  │
└──────────────────────┘  │
┌────────────┐  ┌────────▼────┐  ┌────────────┐
│  Packet    │  │   Flow      │  │  Anomaly   │
│  Capture   │  │  Analysis   │  │  Detection │
└─────┬──────┘  └─────┬───────┘  └─────┬──────┘
      │               │                │
      └───────────────┴────────────────┘
                      │
              ┌───────▼────────┐
              │ Network Metrics│
              │ + Behavior Data│
              └───────┬────────┘
                      │
┌──────────────────────┐  │
│ LAYER 5: DATABASE    │  │
└──────────────────────┘  │
         ┌───────────────▼────────────────┐
         │      PostgreSQL/SQLite         │
         │  ┌──────────────────────────┐  │
         │  │ devices | cves | scans   │  │
         │  │ vulns | features | mldata│  │
         │  └──────────────┬───────────┘  │
         └─────────────────┼───────────────┘
                           │
┌──────────────────────┐   │
│ LAYER 6: FEATURES    │   │
└──────────────────────┘   │
    ┌──────────────────────▼─────────────────────┐
    │     FEATURE ENGINEERING PIPELINE           │
    │  ┌──────────────────────────────────────┐  │
    │  │ 20 KEY PREDICTIVE FEATURES:          │  │
    │  │ • open_ports_count                   │  │
    │  │ • known_cve_count                    │  │
    │  │ • cvss_max_score                     │  │
    │  │ • exploit_available_count            │  │
    │  │ • default_password_status            │  │
    │  │ • weak_password_detected             │  │
    │  │ • encryption_enabled                 │  │
    │  │ • external_access                    │  │
    │  │ • firmware_age_days                  │  │
    │  │ • patch_delay_days                   │  │
    │  │ • insecure_services_count            │  │
    │  │ • traffic_volume_mbps                │  │
    │  │ • connection_count                   │  │
    │  │ • anomaly_score                      │  │
    │  │ • protocol_risk_score                │  │
    │  │ • geographic_risk_factor             │  │
    │  │ • device_exposure_hours              │  │
    │  │ • failed_auth_attempts               │  │
    │  │ • config_hardening_score             │  │
    │  │ • vendor_security_rating             │  │
    │  └──────────────────────────────────────┘  │
    │  ┌──────────────────────────────────────┐  │
    │  │ 9 SUPPORTING FEATURES:               │  │
    │  │ • manufacturer_encoded               │  │
    │  │ • model_encoded                      │  │
    │  │ • os_type_encoded                    │  │
    │  │ • protocol_type_encoded              │  │
    │  │ • region_encoded                     │  │
    │  │ • device_type_encoded                │  │
    │  │ • scan_source_encoded                │  │
    │  │ • external_ip_detected_encoded       │  │
    │  │ • patch_status_encoded               │  │
    │  └──────────────────────────────────────┘  │
    └────────────────────┬───────────────────────┘
                         │
┌──────────────────────┐ │
│  LAYER 7: ML MODELS  │ │
└──────────────────────┘ │
    ┌────────────────────▼───────────────────────┐
    │         ML SUBSYSTEM (4 Models)            │
    │  ┌──────────────────────────────────────┐  │
    │  │ MODEL 1: breach_probability          │  │
    │  │ Type: Regression (0.0 - 1.0)         │  │
    │  │ Algorithm: Gradient Boosting         │  │
    │  │ Output: P(breach in next 30 days)    │  │
    │  └──────────────────────────────────────┘  │
    │  ┌──────────────────────────────────────┐  │
    │  │ MODEL 2: attack_type_prediction      │  │
    │  │ Type: Multiclass Classification      │  │
    │  │ Classes: credential_attack,          │  │
    │  │   buffer_overflow, injection,        │  │
    │  │   DoS, backdoor, firmware_exploit    │  │
    │  │ Algorithm: Random Forest             │  │
    │  └──────────────────────────────────────┘  │
    │  ┌──────────────────────────────────────┐  │
    │  │ MODEL 3: compromise_impact_score     │  │
    │  │ Type: Regression (0 - 100)           │  │
    │  │ Algorithm: XGBoost                   │  │
    │  │ Output: Business impact severity     │  │
    │  └──────────────────────────────────────┘  │
    │  ┌──────────────────────────────────────┐  │
    │  │ MODEL 4: future_vulnerability_forecast│ │
    │  │ Type: Time-series Regression         │  │
    │  │ Algorithm: LSTM/Prophet              │  │
    │  │ Output: Expected vulns in 90 days    │  │
    │  └──────────────────────────────────────┘  │
    └────────────────────┬───────────────────────┘
                         │
┌──────────────────────┐ │
│ LAYER 8: RISK ENGINE │ │
└──────────────────────┘ │
         ┌───────────────▼────────────────┐
         │   RISK SCORING & REMEDIATION   │
         │  ┌──────────────────────────┐  │
         │  │ • vulnerability_status   │  │
         │  │ • predicted_risk_level   │  │
         │  │ • exploitability_score   │  │
         │  │ • time_to_exploit_hours  │  │
         │  │ • remediation_priority   │  │
         │  │ • mitigation_steps       │  │
         │  └──────────────┬───────────┘  │
         └─────────────────┼───────────────┘
                           │
┌──────────────────────┐  │
│   LAYER 9: API       │  │
└──────────────────────┘  │
    ┌──────────────────────▼─────────────────────┐
    │         REST API LAYER                     │
    │  ┌──────────────────────────────────────┐  │
    │  │ POST /scan/ip-range                  │  │
    │  │ POST /scan/by-manufacturer           │  │
    │  │ POST /scan/by-model                  │  │
    │  │ POST /scan/by-country                │  │
    │  │ GET  /devices                        │  │
    │  │ GET  /devices/{id}/vulnerabilities   │  │
    │  │ GET  /devices/{id}/predictions       │  │
    │  │ GET  /devices/{id}/recommendations   │  │
    │  │ GET  /dashboard/global-map           │  │
    │  │ GET  /dashboard/statistics           │  │
    │  │ POST /ml/predict                     │  │
    │  │ GET  /reports/generate               │  │
    │  └──────────────────────────────────────┘  │
    └────────────────────┬───────────────────────┘
                         │
┌──────────────────────┐ │
│ LAYER 10: DASHBOARD  │ │
└──────────────────────┘ │
    ┌────────────────────▼───────────────────────┐
    │      EXCLUSIVE GUI DASHBOARD               │
    │  ┌──────────────────────────────────────┐  │
    │  │ • Global Interactive Map (Folium)    │  │
    │  │ • Device Discovery Table             │  │
    │  │ • Vulnerability Heatmap              │  │
    │  │ • Real-time Risk Metrics             │  │
    │  │ • CVE Timeline Visualization         │  │
    │  │ • ML Prediction Charts               │  │
    │  │ • Remediation Task Board             │  │
    │  │ • Report Export (PDF/Excel)          │  │
    │  └──────────────────────────────────────┘  │
    └────────────────────────────────────────────┘
```

---

## 3. DATA FLOW PIPELINE

### 3.1 Discovery → Storage Flow
```
IP Range Input → Nmap/Shodan Scan → Device Detection → 
Fingerprinting → Database Insert (devices table)
```

### 3.2 CVE Mapping Flow
```
Device Fingerprint → CPE String Generation → NVD API Query → 
CVE Matching → Exploit DB Lookup → Database Insert (cves, vulnerabilities tables)
```

### 3.3 Traffic Analysis Flow
```
Packet Capture → Flow Aggregation → Anomaly Detection → 
Feature Extraction → Database Insert (network_metrics table)
```

### 3.4 Feature Engineering Flow
```
Raw Data (devices + cves + network) → Feature Extraction → 
Normalization → Encoding → Feature Vector (29 dimensions)
```

### 3.5 ML Prediction Flow
```
Feature Vector → Model 1 (breach_probability) → 
Model 2 (attack_type) → Model 3 (impact_score) → 
Model 4 (future_vulns) → Risk Aggregation → Database Insert (predictions table)
```

### 3.6 Visualization Flow
```
Database → API Endpoints → JSON Response → 
Dashboard Rendering → Interactive Map + Charts
```

---

## 4. DATABASE SCHEMA

### 4.1 Core Tables

#### `devices`
Stores all discovered CCTV/DVR devices.
```sql
CREATE TABLE devices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ip_address TEXT UNIQUE NOT NULL,
    latitude REAL,
    longitude REAL,
    device_type TEXT,
    device_type2 TEXT,
    manufacturer TEXT,
    model_number TEXT,
    firmware_version TEXT,
    os_type TEXT,
    region TEXT,
    country_code TEXT,
    discovered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_scan TIMESTAMP,
    status TEXT DEFAULT 'active'
);
```

#### `cves`
CVE database with detailed vulnerability information.
```sql
CREATE TABLE cves (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cve_id TEXT UNIQUE NOT NULL,
    description TEXT,
    cvss_score REAL,
    cvss_vector TEXT,
    severity TEXT,
    published_date DATE,
    modified_date DATE,
    cpe_match TEXT,
    exploit_available BOOLEAN DEFAULT 0,
    exploit_db_id TEXT,
    mitigation TEXT
);
```

#### `device_vulnerabilities`
Maps devices to their CVEs.
```sql
CREATE TABLE device_vulnerabilities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id INTEGER NOT NULL,
    cve_id INTEGER NOT NULL,
    detection_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status TEXT DEFAULT 'open',
    exploitability_score REAL,
    FOREIGN KEY (device_id) REFERENCES devices(id),
    FOREIGN KEY (cve_id) REFERENCES cves(id)
);
```

#### `scans`
Scan results with port and service information.
```sql
CREATE TABLE scans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id INTEGER NOT NULL,
    scan_type TEXT,
    open_ports_count INTEGER,
    port_list TEXT,
    protocol_type TEXT,
    encryption_enabled BOOLEAN,
    external_access BOOLEAN,
    external_ip_detected BOOLEAN,
    default_password_status TEXT,
    weak_password_detected BOOLEAN,
    insecure_services_count INTEGER,
    scan_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    scan_source TEXT,
    FOREIGN KEY (device_id) REFERENCES devices(id)
);
```

#### `network_metrics`
Network traffic analysis data.
```sql
CREATE TABLE network_metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id INTEGER NOT NULL,
    traffic_volume_mbps REAL,
    connection_count INTEGER,
    unique_peers INTEGER,
    avg_packet_size INTEGER,
    flow_duration_seconds INTEGER,
    anomaly_score REAL,
    collected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (device_id) REFERENCES devices(id)
);
```

#### `features`
Engineered features for ML models.
```sql
CREATE TABLE features (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id INTEGER NOT NULL,
    open_ports_count INTEGER,
    known_cve_count INTEGER,
    cvss_max_score REAL,
    exploit_available_count INTEGER,
    default_password_status INTEGER,
    weak_password_detected INTEGER,
    encryption_enabled INTEGER,
    external_access INTEGER,
    firmware_age_days INTEGER,
    patch_delay_days INTEGER,
    insecure_services_count INTEGER,
    traffic_volume_mbps REAL,
    connection_count INTEGER,
    anomaly_score REAL,
    protocol_risk_score REAL,
    geographic_risk_factor REAL,
    device_exposure_hours INTEGER,
    failed_auth_attempts INTEGER,
    config_hardening_score REAL,
    vendor_security_rating INTEGER,
    manufacturer_encoded INTEGER,
    model_encoded INTEGER,
    os_type_encoded INTEGER,
    protocol_type_encoded INTEGER,
    region_encoded INTEGER,
    device_type_encoded INTEGER,
    scan_source_encoded INTEGER,
    external_ip_detected_encoded INTEGER,
    patch_status_encoded INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (device_id) REFERENCES devices(id)
);
```

#### `predictions`
ML model predictions.
```sql
CREATE TABLE predictions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id INTEGER NOT NULL,
    breach_probability REAL,
    attack_type_prediction TEXT,
    attack_type_confidence REAL,
    compromise_impact_score REAL,
    future_vulnerability_forecast INTEGER,
    vulnerability_status TEXT,
    predicted_risk_level TEXT,
    time_to_exploit_hours INTEGER,
    model_version TEXT,
    prediction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (device_id) REFERENCES devices(id)
);
```

#### `remediation_recommendations`
Automated mitigation guidance.
```sql
CREATE TABLE remediation_recommendations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id INTEGER NOT NULL,
    vulnerability_id INTEGER,
    priority TEXT,
    recommendation TEXT,
    estimated_effort TEXT,
    status TEXT DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (device_id) REFERENCES devices(id),
    FOREIGN KEY (vulnerability_id) REFERENCES device_vulnerabilities(id)
);
```

---

## 5. ML MODEL SPECIFICATIONS

### 5.1 Model 1: breach_probability
- **Type:** Regression
- **Range:** 0.0 to 1.0
- **Algorithm:** Gradient Boosting Regressor (XGBoost)
- **Input Features:** All 29 features
- **Output:** Probability of breach within next 30 days
- **Evaluation Metrics:** MAE, RMSE, R²
- **Training Data:** Historical breach incidents + simulated data

### 5.2 Model 2: attack_type_prediction
- **Type:** Multiclass Classification
- **Classes:** 
  - credential_attack
  - buffer_overflow
  - injection
  - denial_of_service
  - backdoor
  - firmware_exploit
- **Algorithm:** Random Forest Classifier
- **Input Features:** All 29 features
- **Output:** Most likely attack vector + confidence
- **Evaluation Metrics:** Accuracy, Precision, Recall, F1-Score, Confusion Matrix
- **Training Data:** Labeled attack patterns from CVE descriptions

### 5.3 Model 3: compromise_impact_score
- **Type:** Regression
- **Range:** 0 to 100
- **Algorithm:** XGBoost Regressor
- **Input Features:** All 29 features + breach_probability
- **Output:** Business impact severity score
- **Evaluation Metrics:** MAE, RMSE, R²
- **Training Data:** Security incident reports with impact assessments

### 5.4 Model 4: future_vulnerability_forecast
- **Type:** Time-series Regression
- **Range:** 0 to N (integer count)
- **Algorithm:** LSTM Neural Network / Facebook Prophet
- **Input Features:** Historical vulnerability trends + device features
- **Output:** Expected number of new vulnerabilities in next 90 days
- **Evaluation Metrics:** MAE, MAPE, RMSE
- **Training Data:** Time-series CVE publication data per device category

---

## 6. RISK SCORING ENGINE

### 6.1 Formula: vulnerability_status
```
if breach_probability > 0.7:
    status = "CRITICAL"
elif breach_probability > 0.5:
    status = "HIGH"
elif breach_probability > 0.3:
    status = "MEDIUM"
else:
    status = "LOW"
```

### 6.2 Formula: predicted_risk_level
```
risk_score = (
    breach_probability * 0.35 +
    (compromise_impact_score / 100) * 0.30 +
    (known_cve_count / 10) * 0.15 +
    (cvss_max_score / 10) * 0.20
)

if risk_score > 0.8:
    risk_level = "CRITICAL"
elif risk_score > 0.6:
    risk_level = "HIGH"
elif risk_score > 0.4:
    risk_level = "MEDIUM"
else:
    risk_level = "LOW"
```

### 6.3 Formula: time_to_exploit_hours
```
base_time = 720  # 30 days in hours

time_to_exploit = int(
    base_time * (1 - breach_probability) * 
    (1 - exploit_available_count / max(known_cve_count, 1)) *
    (encryption_enabled * 0.5 + 0.5)
)
```

### 6.4 Formula: exploitability_score
```
exploitability = min(100, (
    cvss_score * 10 +
    exploit_available * 30 +
    (1 - encryption_enabled) * 20 +
    external_access * 15 +
    default_password_status * 25
))
```

---

## 7. API ENDPOINTS

### 7.1 Scanning Operations
- `POST /scan/ip-range` - Scan devices in IP range (e.g., 192.168.1.0/24)
- `POST /scan/by-manufacturer` - Scan all devices from manufacturer
- `POST /scan/by-model` - Scan specific device model
- `POST /scan/by-country` - Scan all devices in country

### 7.2 Device Management
- `GET /devices` - List all discovered devices
- `GET /devices/{id}` - Get device details
- `GET /devices/{id}/vulnerabilities` - Get device CVEs
- `GET /devices/{id}/predictions` - Get ML predictions
- `GET /devices/{id}/recommendations` - Get remediation steps

### 7.3 Dashboard Data
- `GET /dashboard/global-map` - GeoJSON data for map
- `GET /dashboard/statistics` - Summary statistics
- `GET /dashboard/risk-distribution` - Risk level breakdown

### 7.4 ML Operations
- `POST /ml/predict` - Run predictions for device(s)
- `POST /ml/retrain` - Trigger model retraining
- `GET /ml/model-performance` - Get model metrics

### 7.5 Reporting
- `GET /reports/generate` - Generate PDF/Excel report
- `GET /reports/cve-summary` - CVE summary report

---

## 8. DASHBOARD FEATURES

### 8.1 Global Interactive Map
- Leaflet/Folium-based world map
- Device markers colored by risk level
- Clustering for dense areas
- Click for device details popup
- Heatmap overlay for vulnerability density

### 8.2 Device Discovery Table
- Sortable, filterable data table
- Columns: IP, Make, Model, Firmware, Risk Level, CVE Count
- Export to CSV/Excel
- Bulk actions (rescan, archive)

### 8.3 Vulnerability Dashboard
- CVE timeline chart
- Top 10 most common vulnerabilities
- Severity distribution pie chart
- Exploitability radar chart

### 8.4 ML Prediction Visualization
- Breach probability gauge
- Attack type prediction bar chart
- Impact score heatmap
- Future vulnerability trend line

### 8.5 Remediation Task Board
- Kanban-style board (To Do, In Progress, Done)
- Priority-sorted recommendations
- Estimated effort indicators
- Assignment tracking

---

## 9. SCALABILITY CONSIDERATIONS

### 9.1 Horizontal Scaling
- Microservices architecture
- Docker containerization
- Kubernetes orchestration
- Load balancing (Nginx/HAProxy)

### 9.2 Database Optimization
- Indexing on ip_address, cve_id, device_id
- Partitioning by scan_date
- Read replicas for dashboard queries
- Caching layer (Redis)

### 9.3 ML Model Serving
- Separate inference service
- Model versioning
- A/B testing infrastructure
- GPU acceleration for LSTM models

---

## 10. SECURITY & COMPLIANCE

### 10.1 Authentication & Authorization
- JWT-based API authentication
- Role-based access control (RBAC)
- Audit logging

### 10.2 Data Protection
- Encrypted database storage
- TLS/SSL for all communications
- PII data anonymization

### 10.3 Compliance
- GDPR-compliant data handling
- SOC 2 Type II controls
- NIST Cybersecurity Framework alignment

---

## 11. DEPLOYMENT ARCHITECTURE

```
┌─────────────────────────────────────────────┐
│            Production Deployment             │
├─────────────────────────────────────────────┤
│                                             │
│  ┌────────────┐      ┌────────────┐        │
│  │  NGINX LB  │◄────►│  NGINX LB  │        │
│  └──────┬─────┘      └──────┬─────┘        │
│         │                   │              │
│  ┌──────▼──────┐    ┌───────▼──────┐       │
│  │  API Server │    │  API Server  │       │
│  │   (FastAPI) │    │   (FastAPI)  │       │
│  └──────┬──────┘    └───────┬──────┘       │
│         │                   │              │
│         └───────┬───────────┘              │
│                 │                          │
│         ┌───────▼────────┐                 │
│         │   PostgreSQL   │                 │
│         │   (Master)     │                 │
│         └───────┬────────┘                 │
│                 │                          │
│         ┌───────▼────────┐                 │
│         │   PostgreSQL   │                 │
│         │   (Replica)    │                 │
│         └────────────────┘                 │
│                                             │
│  ┌──────────────────────────────┐          │
│  │      ML Inference Service     │          │
│  │      (GPU-accelerated)        │          │
│  └──────────────────────────────┘          │
│                                             │
│  ┌──────────────────────────────┐          │
│  │      Scanner Workers (K8s)    │          │
│  │  ┌─────┐ ┌─────┐ ┌─────┐     │          │
│  │  │ Pod │ │ Pod │ │ Pod │     │          │
│  │  └─────┘ └─────┘ └─────┘     │          │
│  └──────────────────────────────┘          │
│                                             │
│  ┌──────────────────────────────┐          │
│  │      Dashboard (Streamlit)    │          │
│  └──────────────────────────────┘          │
│                                             │
└─────────────────────────────────────────────┘
```

---

**Document Version:** 1.0  
**Last Updated:** November 25, 2025  
**Classification:** Internal Use
