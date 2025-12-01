import sqlite3
import json
import os

# Using a relative path assumes you run Python from the project root
DB_PATH = os.path.join("database", "cctv.db")


def get_connection():
    return sqlite3.connect(DB_PATH)


# ---------------------------
# DEVICE OPERATIONS
# ---------------------------

def insert_device(ip_address=None, ip=None, model=None, firmware=None, location="0.0,0.0", 
                 manufacturer="Unknown", device_type="IP Camera", 
                 country="Unknown", country_code="", city="Unknown",
                 model_number=None, firmware_version=None, latitude=None, longitude=None):
    """Insert or update device with full details - handles both formats"""
    conn = get_connection()
    cur = conn.cursor()
    
    # Handle both ip and ip_address
    device_ip = ip_address or ip
    device_model = model_number or model or "Unknown"
    device_firmware = firmware_version or firmware or "Unknown"
    
    # Parse location if lat/lon not provided
    if latitude is None or longitude is None:
        try:
            lat, lon = location.split(',')
            latitude = float(lat.strip())
            longitude = float(lon.strip())
        except:
            latitude = 0.0
            longitude = 0.0
    
    # Try with full schema first
    try:
        cur.execute("""
            INSERT OR REPLACE INTO devices 
            (ip_address, manufacturer, model_number, firmware_version, 
             latitude, longitude, device_type, country_code, region, last_scan)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
        """, (device_ip, manufacturer, device_model, device_firmware, latitude, longitude, device_type, country_code, city))
    except sqlite3.OperationalError:
        # Fall back to basic table
        try:
            cur.execute("""
                INSERT OR IGNORE INTO devices (ip, model, firmware, location)
                VALUES (?, ?, ?, ?)
            """, (device_ip, device_model, device_firmware, location))
        except:
            # Create basic table if it doesn't exist
            cur.execute("""
                CREATE TABLE IF NOT EXISTS devices (
                    ip TEXT PRIMARY KEY,
                    model TEXT,
                    firmware TEXT,
                    location TEXT
                )
            """)
            cur.execute("""
                INSERT OR IGNORE INTO devices (ip, model, firmware, location)
                VALUES (?, ?, ?, ?)
            """, (ip, model, firmware, location))
    
    conn.commit()
    conn.close()


def fetch_all_devices():
    """Fetch all devices with full details"""
    conn = get_connection()
    cur = conn.cursor()
    
    # Try to fetch from full schema
    try:
        cur.execute("""
            SELECT ip_address, manufacturer, model_number, firmware_version,
                   latitude, longitude, device_type, country_code, region, last_scan
            FROM devices
        """)
        rows = cur.fetchall()
        devices = []
        for row in rows:
            ip, mfg, model, fw, lat, lon, dev_type, cc, region, last_scan = row
            
            devices.append({
                "ip": ip,
                "ip_address": ip,
                "model": model,
                "firmware": fw,
                "firmware_version": fw,
                "location": f"{lat},{lon}",
                "latitude": lat or 0.0,
                "longitude": lon or 0.0,
                "manufacturer": mfg or "Unknown",
                "device_type": dev_type or "IP Camera",
                "country": region or "Unknown",
                "country_code": cc or "",
                "city": region or "Unknown",
                "last_scan": last_scan
            })
    except sqlite3.OperationalError:
        # Fall back to basic table
        try:
            cur.execute("SELECT ip, model, firmware, location FROM devices")
            rows = cur.fetchall()
            devices = []
            for ip, model, fw, loc in rows:
                # Try to parse manufacturer from model
                manufacturer = "Unknown"
                if "hikvision" in model.lower() or "ds-" in model.lower():
                    manufacturer = "Hikvision"
                elif "dahua" in model.lower() or "dh-" in model.lower():
                    manufacturer = "Dahua"
                
                try:
                    lat, lon = loc.split(',')
                    latitude = float(lat.strip())
                    longitude = float(lon.strip())
                except:
                    latitude = 0.0
                    longitude = 0.0
                
                devices.append({
                    "ip": ip,
                    "ip_address": ip,
                    "model": model,
                    "firmware": fw,
                    "firmware_version": fw,
                    "location": loc,
                    "latitude": latitude,
                    "longitude": longitude,
                    "manufacturer": manufacturer,
                    "device_type": "IP Camera",
                    "country": "Unknown",
                    "country_code": "",
                    "city": "Unknown"
                })
        except:
            devices = []
    
    conn.close()
    return devices


# ---------------------------
# SCAN OPERATIONS
# ---------------------------

def insert_scan_result(device_ip, ports):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO scans (device_ip, ports, scan_time)
        VALUES (?, ?, datetime('now'))
    """, (device_ip, json.dumps(ports)))
    conn.commit()
    conn.close()


def fetch_all_scans():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT device_ip, ports, scan_time FROM scans")
    rows = cur.fetchall()
    conn.close()

    scans = []
    for device_ip, ports_json, scan_time in rows:
        ports = json.loads(ports_json) if ports_json else []
        scans.append({
            "device_ip": device_ip,
            "ports": ports,
            "scan_time": scan_time,
        })
    return scans


# ---------------------------
# PENTEST OPERATIONS
# ---------------------------

def insert_pentest_result(device_ip, issues=None, risk_score=50, 
                         rtsp_exposed=False, http_only=True,
                         outdated_firmware=False, default_creds_risk=False,
                         open_ports_count=0, risk=None, r1=None, r2=None, r3=None, r4=None):
    """Insert pentest result - handles both old and new formats"""
    conn = get_connection()
    cur = conn.cursor()
    
    # Handle old format parameters
    if risk is not None:
        risk_score = risk
    if r1 is not None:
        rtsp_exposed = bool(r1)
    if r2 is not None:
        http_only = bool(r2)
    if r3 is not None:
        outdated_firmware = bool(r3)
    if r4 is not None:
        default_creds_risk = bool(r4)
    
    # Ensure issues is a list
    if issues is None:
        issues = []
    elif not isinstance(issues, list):
        issues = [str(issues)]
    
    cur.execute("""
        INSERT INTO pentest_results
        (device_ip, issues, risk_score, rtsp_exposed, http_only,
         outdated_firmware, default_creds_risk, pentest_time)
        VALUES (?, ?, ?, ?, ?, ?, ?, datetime('now'))
    """, (
        device_ip,
        json.dumps(issues),
        risk_score,
        int(rtsp_exposed),
        int(http_only),
        int(outdated_firmware),
        int(default_creds_risk)
    ))
    conn.commit()
    conn.close()


def fetch_all_pentest_results():
    """Fetch pentest results joined with device information"""
    conn = get_connection()
    cur = conn.cursor()
    
    # Try to join with devices table for full information
    try:
        cur.execute("""
            SELECT p.device_ip, p.issues, p.risk_score, p.rtsp_exposed, p.http_only,
                   p.outdated_firmware, p.default_creds_risk, p.pentest_time,
                   d.manufacturer, d.model_number, d.firmware_version, d.device_type,
                   d.country_code, d.region, d.latitude, d.longitude
            FROM pentest_results p
            LEFT JOIN devices d ON p.device_ip = d.ip_address
        """)
        rows = cur.fetchall()
        
        results = []
        for row in rows:
            (device_ip, issues_json, risk, r1, r2, r3, r4, pentest_time,
             manufacturer, model, firmware, device_type, country_code, city, lat, lon) = row
            
            issues = json.loads(issues_json) if issues_json else []
            results.append({
                "device_ip": device_ip,
                "ip_address": device_ip,
                "issues": issues,
                "risk_score": risk,
                "rtsp_exposed": bool(r1),
                "http_only": bool(r2),
                "outdated_firmware": bool(r3),
                "default_creds_risk": bool(r4),
                "pentest_time": pentest_time,
                "manufacturer": manufacturer or "Unknown",
                "model": model or "Unknown",
                "firmware_version": firmware or "Unknown",
                "firmware": firmware or "Unknown",
                "device_type": device_type or "IP Camera",
                "country_code": country_code or "",
                "city": city or "Unknown",
                "country": city or "Unknown",
                "latitude": lat or 0.0,
                "longitude": lon or 0.0,
                "open_ports": [],  # Placeholder
            })
    except sqlite3.OperationalError:
        # Fall back to basic query
        cur.execute("""
            SELECT device_ip, issues, risk_score, rtsp_exposed, http_only,
                   outdated_firmware, default_creds_risk, pentest_time
            FROM pentest_results
        """)
        rows = cur.fetchall()
        
        results = []
        for (device_ip, issues_json, risk, r1, r2, r3, r4, pentest_time) in rows:
            issues = json.loads(issues_json) if issues_json else []
            results.append({
                "device_ip": device_ip,
                "issues": issues,
                "risk_score": risk,
                "rtsp_exposed": bool(r1),
                "http_only": bool(r2),
                "outdated_firmware": bool(r3),
                "default_creds_risk": bool(r4),
                "pentest_time": pentest_time,
            })
    
    conn.close()
    return results


# ---------------------------
# ML PREDICTION OPERATIONS
# ---------------------------

def insert_prediction(device_ip, level, score, version):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO predictions
        (device_ip, predicted_risk_level, prediction_score, model_version, created_at)
        VALUES (?, ?, ?, ?, datetime('now'))
    """, (device_ip, level, score, version))
    conn.commit()
    conn.close()


def insert_predictions_batch(predictions_list):
    """
    Insert multiple predictions in a single transaction (optimized for bulk inserts)
    
    Args:
        predictions_list: List of tuples (device_ip, level, score, version)
    """
    if not predictions_list:
        return
    
    conn = get_connection()
    cur = conn.cursor()
    
    cur.executemany("""
        INSERT INTO predictions
        (device_ip, predicted_risk_level, prediction_score, model_version, created_at)
        VALUES (?, ?, ?, ?, datetime('now'))
    """, predictions_list)
    
    conn.commit()
    conn.close()


def fetch_all_predictions():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT device_ip, predicted_risk_level, prediction_score,
               model_version, created_at
        FROM predictions
    """)
    rows = cur.fetchall()
    conn.close()

    predictions = []
    for device_ip, level, score, version, created_at in rows:
        predictions.append({
            "device_ip": device_ip,
            "predicted_risk_level": level,
            "prediction_score": float(score),
            "model_version": version,
            "created_at": created_at,
        })
    return predictions
