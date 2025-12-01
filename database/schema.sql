-- ==============================================================================
-- COMPREHENSIVE DATABASE SCHEMA FOR AUTOMATED VAPT FRAMEWORK
-- Version: 2.0
-- Last Updated: 2025-11-25
-- ==============================================================================

-- ==============================================================================
-- CORE TABLES
-- ==============================================================================

-- Devices table: stores all discovered CCTV/DVR devices
CREATE TABLE IF NOT EXISTS devices (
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
    mac_address TEXT,
    vendor_oui TEXT,
    isp TEXT,
    asn INTEGER,
    discovered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_scan TIMESTAMP,
    status TEXT DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- CVEs table: comprehensive CVE database
CREATE TABLE IF NOT EXISTS cves (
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
    metasploit_module TEXT,
    mitigation TEXT,
    references TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Device vulnerabilities: maps devices to their CVEs
CREATE TABLE IF NOT EXISTS device_vulnerabilities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id INTEGER NOT NULL,
    cve_id INTEGER NOT NULL,
    detection_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status TEXT DEFAULT 'open',
    exploitability_score REAL,
    verified BOOLEAN DEFAULT 0,
    false_positive BOOLEAN DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (device_id) REFERENCES devices(id) ON DELETE CASCADE,
    FOREIGN KEY (cve_id) REFERENCES cves(id) ON DELETE CASCADE
);

-- Scan results table: stores detailed scan information
CREATE TABLE IF NOT EXISTS scans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id INTEGER NOT NULL,
    scan_type TEXT,
    open_ports_count INTEGER,
    port_list TEXT,
    protocol_type TEXT,
    encryption_enabled BOOLEAN DEFAULT 0,
    external_access BOOLEAN DEFAULT 0,
    external_ip_detected BOOLEAN DEFAULT 0,
    default_password_status TEXT,
    weak_password_detected BOOLEAN DEFAULT 0,
    insecure_services_count INTEGER DEFAULT 0,
    scan_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    scan_source TEXT,
    scan_duration_seconds INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (device_id) REFERENCES devices(id) ON DELETE CASCADE
);

-- Network metrics: traffic analysis data
CREATE TABLE IF NOT EXISTS network_metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id INTEGER NOT NULL,
    traffic_volume_mbps REAL DEFAULT 0.0,
    connection_count INTEGER DEFAULT 0,
    unique_peers INTEGER DEFAULT 0,
    avg_packet_size INTEGER DEFAULT 0,
    flow_duration_seconds INTEGER DEFAULT 0,
    anomaly_score REAL DEFAULT 0.0,
    failed_auth_attempts INTEGER DEFAULT 0,
    collected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (device_id) REFERENCES devices(id) ON DELETE CASCADE
);

-- Pentest results table: penetration testing outputs
CREATE TABLE IF NOT EXISTS pentest_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id INTEGER NOT NULL,
    issues TEXT,
    risk_score INTEGER DEFAULT 0,
    rtsp_exposed BOOLEAN DEFAULT 0,
    http_only BOOLEAN DEFAULT 0,
    outdated_firmware BOOLEAN DEFAULT 0,
    default_creds_risk BOOLEAN DEFAULT 0,
    pentest_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    pentest_type TEXT DEFAULT 'automated',
    FOREIGN KEY (device_id) REFERENCES devices(id) ON DELETE CASCADE
);

-- ==============================================================================
-- ML FEATURE TABLES
-- ==============================================================================

-- Features table: engineered features for ML models
CREATE TABLE IF NOT EXISTS features (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id INTEGER NOT NULL UNIQUE,
    -- Key Predictive Features (20)
    open_ports_count INTEGER DEFAULT 0,
    known_cve_count INTEGER DEFAULT 0,
    cvss_max_score REAL DEFAULT 0.0,
    exploit_available_count INTEGER DEFAULT 0,
    default_password_status INTEGER DEFAULT 0,
    weak_password_detected INTEGER DEFAULT 0,
    encryption_enabled INTEGER DEFAULT 0,
    external_access INTEGER DEFAULT 0,
    firmware_age_days INTEGER DEFAULT 0,
    patch_delay_days INTEGER DEFAULT 0,
    insecure_services_count INTEGER DEFAULT 0,
    traffic_volume_mbps REAL DEFAULT 0.0,
    connection_count INTEGER DEFAULT 0,
    anomaly_score REAL DEFAULT 0.0,
    protocol_risk_score REAL DEFAULT 0.0,
    geographic_risk_factor REAL DEFAULT 0.0,
    device_exposure_hours INTEGER DEFAULT 0,
    failed_auth_attempts INTEGER DEFAULT 0,
    config_hardening_score REAL DEFAULT 0.0,
    vendor_security_rating INTEGER DEFAULT 3,
    -- Supporting Features (9)
    manufacturer_encoded INTEGER DEFAULT 0,
    model_encoded INTEGER DEFAULT 0,
    os_type_encoded INTEGER DEFAULT 0,
    protocol_type_encoded INTEGER DEFAULT 0,
    region_encoded INTEGER DEFAULT 0,
    device_type_encoded INTEGER DEFAULT 0,
    scan_source_encoded INTEGER DEFAULT 0,
    external_ip_detected_encoded INTEGER DEFAULT 0,
    patch_status_encoded INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (device_id) REFERENCES devices(id) ON DELETE CASCADE
);

-- ==============================================================================
-- ML PREDICTION TABLES
-- ==============================================================================

-- Predictions table: ML model outputs
CREATE TABLE IF NOT EXISTS predictions (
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
    model_version TEXT DEFAULT 'v1',
    prediction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (device_id) REFERENCES devices(id) ON DELETE CASCADE
);

-- ==============================================================================
-- REMEDIATION TABLES
-- ==============================================================================

-- Remediation recommendations: automated mitigation guidance
CREATE TABLE IF NOT EXISTS remediation_recommendations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id INTEGER NOT NULL,
    vulnerability_id INTEGER,
    priority TEXT,
    action TEXT,
    description TEXT,
    steps TEXT,
    estimated_effort TEXT,
    business_impact TEXT,
    cvss_reduction REAL,
    cve_references TEXT,
    status TEXT DEFAULT 'pending',
    assigned_to TEXT,
    due_date DATE,
    completed_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (device_id) REFERENCES devices(id) ON DELETE CASCADE,
    FOREIGN KEY (vulnerability_id) REFERENCES device_vulnerabilities(id) ON DELETE CASCADE
);

-- ==============================================================================
-- AUDIT & TRACKING TABLES
-- ==============================================================================

-- Audit log: track all system activities
CREATE TABLE IF NOT EXISTS audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT,
    action TEXT,
    resource_type TEXT,
    resource_id INTEGER,
    details TEXT,
    ip_address TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Scan jobs: track scan execution
CREATE TABLE IF NOT EXISTS scan_jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id TEXT UNIQUE NOT NULL,
    scan_type TEXT,
    target TEXT,
    status TEXT DEFAULT 'pending',
    devices_found INTEGER DEFAULT 0,
    devices_scanned INTEGER DEFAULT 0,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    error_message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ==============================================================================
-- INDEXES FOR PERFORMANCE
-- ==============================================================================

CREATE INDEX IF NOT EXISTS idx_devices_ip ON devices(ip_address);
CREATE INDEX IF NOT EXISTS idx_devices_manufacturer ON devices(manufacturer);
CREATE INDEX IF NOT EXISTS idx_devices_status ON devices(status);
CREATE INDEX IF NOT EXISTS idx_cves_cve_id ON cves(cve_id);
CREATE INDEX IF NOT EXISTS idx_cves_cvss ON cves(cvss_score);
CREATE INDEX IF NOT EXISTS idx_device_vulns_device ON device_vulnerabilities(device_id);
CREATE INDEX IF NOT EXISTS idx_device_vulns_cve ON device_vulnerabilities(cve_id);
CREATE INDEX IF NOT EXISTS idx_device_vulns_status ON device_vulnerabilities(status);
CREATE INDEX IF NOT EXISTS idx_scans_device ON scans(device_id);
CREATE INDEX IF NOT EXISTS idx_scans_time ON scans(scan_time);
CREATE INDEX IF NOT EXISTS idx_features_device ON features(device_id);
CREATE INDEX IF NOT EXISTS idx_predictions_device ON predictions(device_id);
CREATE INDEX IF NOT EXISTS idx_predictions_risk ON predictions(predicted_risk_level);
CREATE INDEX IF NOT EXISTS idx_remediation_device ON remediation_recommendations(device_id);
CREATE INDEX IF NOT EXISTS idx_remediation_priority ON remediation_recommendations(priority);
CREATE INDEX IF NOT EXISTS idx_remediation_status ON remediation_recommendations(status);

-- ==============================================================================
-- VIEWS FOR COMMON QUERIES
-- ==============================================================================

-- View: Device summary with latest predictions
CREATE VIEW IF NOT EXISTS v_device_summary AS
SELECT 
    d.id,
    d.ip_address,
    d.manufacturer,
    d.model_number,
    d.firmware_version,
    d.country_code,
    d.status,
    f.known_cve_count,
    f.cvss_max_score,
    p.breach_probability,
    p.predicted_risk_level,
    p.attack_type_prediction,
    p.time_to_exploit_hours,
    d.last_scan
FROM devices d
LEFT JOIN features f ON d.id = f.device_id
LEFT JOIN predictions p ON d.id = p.device_id
WHERE d.status = 'active';

-- View: High-risk devices requiring immediate attention
CREATE VIEW IF NOT EXISTS v_critical_devices AS
SELECT 
    d.id,
    d.ip_address,
    d.manufacturer,
    d.model_number,
    p.breach_probability,
    p.predicted_risk_level,
    p.time_to_exploit_hours,
    COUNT(DISTINCT dv.cve_id) as critical_cves
FROM devices d
JOIN predictions p ON d.id = p.device_id
LEFT JOIN device_vulnerabilities dv ON d.id = dv.device_id
WHERE p.predicted_risk_level IN ('CRITICAL', 'HIGH')
  AND d.status = 'active'
GROUP BY d.id
ORDER BY p.breach_probability DESC;

-- View: Vulnerability statistics by manufacturer
CREATE VIEW IF NOT EXISTS v_manufacturer_stats AS
SELECT 
    d.manufacturer,
    COUNT(DISTINCT d.id) as device_count,
    AVG(f.known_cve_count) as avg_cves,
    AVG(f.cvss_max_score) as avg_cvss,
    AVG(p.breach_probability) as avg_breach_prob,
    SUM(CASE WHEN p.predicted_risk_level = 'CRITICAL' THEN 1 ELSE 0 END) as critical_count,
    SUM(CASE WHEN p.predicted_risk_level = 'HIGH' THEN 1 ELSE 0 END) as high_count
FROM devices d
LEFT JOIN features f ON d.id = f.device_id
LEFT JOIN predictions p ON d.id = p.device_id
WHERE d.status = 'active'
GROUP BY d.manufacturer
ORDER BY avg_breach_prob DESC;
