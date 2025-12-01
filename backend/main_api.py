import json
import os
import sys
from datetime import datetime
from typing import Dict, Any, Optional, List
from pydantic import BaseModel

# Add parent directory to path for imports
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response

from backend.db_utils import (
    insert_device,
    insert_scan_result,
    insert_pentest_result,
    fetch_all_devices,
    fetch_all_pentest_results,
    fetch_all_predictions,
    get_connection,
)
from scanner.network_scanner import scan_network, scan_single_ip, get_cctv_devices_only
from ml.ml_engine import predict_and_store_for_all_devices
from utils.pdf_generator import PDFReportGenerator
from utils.global_map_scanner import get_global_map_scanner


# Request models
class ScanIPRangeRequest(BaseModel):
    ip_range: str
    use_cve_api: Optional[bool] = True


class ScanSingleIPRequest(BaseModel):
    ip_address: str
    use_cve_api: Optional[bool] = True


class ScanManufacturerRequest(BaseModel):
    manufacturer: str
    ip_range: Optional[str] = "192.168.1.0/24"


class ScanCountryRequest(BaseModel):
    country_code: str


class GlobalMapSearchRequest(BaseModel):
    location: Optional[str] = None
    model: Optional[str] = None
    vendor: Optional[str] = None
    port: Optional[int] = None
    severity: Optional[str] = None
    max_results: Optional[int] = 100


# ---------------------------------------
# Load settings from config/settings.json
# ---------------------------------------

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SETTINGS_PATH = os.path.join(ROOT_DIR, "config", "settings.json")


def load_settings() -> Dict[str, Any]:
    default = {
        "MODE": "simulation",
        "SHODAN_API_KEY": "",
        "LAB_IP_RANGE": "",
        "MODEL_VERSION": "v1",
    }
    if not os.path.exists(SETTINGS_PATH):
        print(f"[WARN] Settings file not found at {SETTINGS_PATH}. Using defaults.")
        return default

    try:
        with open(SETTINGS_PATH, "r") as f:
            data = json.load(f)
        default.update(data)
    except Exception as e:
        print(f"[WARN] Failed to load settings.json: {e}. Using defaults.")
    return default


SETTINGS = load_settings()
MODEL_VERSION = SETTINGS.get("MODEL_VERSION", "v1")

# NOTE: In future, real Shodan/Nmap scanner code will read
# SETTINGS["SHODAN_API_KEY"] and SETTINGS["LAB_IP_RANGE"].


# -----------------
# FastAPI app setup
# -----------------

app = FastAPI(title="CCTV Security Backend", version="1.0.0")

# Allow Streamlit (usually on port 8501) and local development
origins = [
    "http://localhost",
    "http://127.0.0.1",
    "http://localhost:8501",
    "http://127.0.0.1:8501",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------
# Basic endpoints
# ---------------

@app.get("/health")
def health_check():
    """
    Simple health check endpoint for monitoring.
    """
    return {"status": "ok", "mode": SETTINGS.get("MODE", "simulation")}


# -----------------------------------------------
# Simulated scan + pentest pipeline trigger (M1+M2)
# -----------------------------------------------
# REMOVED: Simulated scan endpoint (static data disabled)
# Data only available through file upload or real network scans
# -----------------------------------------------

# -----------------------------
# Data retrieval for dashboard
# -----------------------------

@app.get("/devices")
def get_devices():
    """
    Return all devices with merged data from scans, pentest, and predictions.
    Returns data in format expected by dashboard.
    """
    # Fetch all data sources
    devices = fetch_all_devices()
    pentest_results = fetch_all_pentest_results()
    predictions = fetch_all_predictions()
    
    # Get CVE counts for each device
    conn = get_connection()
    cur = conn.cursor()
    
    # Create cve_matches table if not exists
    try:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS cve_matches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                device_id INTEGER,
                cve_id TEXT,
                UNIQUE(device_id, cve_id)
            )
        """)
        conn.commit()
    except:
        pass
    
    # Create lookup dictionaries
    pentest_dict = {p['device_ip']: p for p in pentest_results}
    prediction_dict = {p['device_ip']: p for p in predictions}
    
    # Merge data for dashboard
    merged_devices = []
    for idx, device in enumerate(devices, 1):
        ip = device.get('ip', '') or device.get('ip_address', '')
        location = device.get('location', '0,0')
        
        # Parse location
        try:
            lat, lon = location.split(',')
            latitude = float(lat.strip())
            longitude = float(lon.strip())
        except:
            latitude = device.get('latitude', 0.0)
            longitude = device.get('longitude', 0.0)
        
        # Get pentest data
        pentest = pentest_dict.get(ip, {})
        
        # Get prediction data
        prediction = prediction_dict.get(ip, {})
        
        # Extract manufacturer from device or model
        manufacturer = device.get('manufacturer', 'Unknown')
        model = device.get('model', 'Unknown')
        
        if manufacturer == 'Unknown':
            # Basic parsing from model
            if 'hikvision' in model.lower() or 'ds-' in model.lower():
                manufacturer = 'Hikvision'
            elif 'dahua' in model.lower() or 'dh-' in model.lower():
                manufacturer = 'Dahua'
            elif 'axis' in model.lower():
                manufacturer = 'Axis'
            elif 'vivotek' in model.lower():
                manufacturer = 'Vivotek'
        
        # Get CVE count from database
        cve_count = 0
        try:
            # Get device_id from devices table
            cur.execute("SELECT id FROM devices WHERE ip_address = ?", (ip,))
            device_row = cur.fetchone()
            if device_row:
                device_id = device_row[0]
                # Count CVEs for this device
                cur.execute("SELECT COUNT(*) FROM cve_matches WHERE device_id = ?", (device_id,))
                count_row = cur.fetchone()
                if count_row:
                    cve_count = count_row[0]
        except:
            # Fallback to counting from issues
            issues = pentest.get('issues', [])
            cve_count = len([issue for issue in issues if 'CVE' in str(issue)])
        
        # Determine severity based on risk score
        risk_score = pentest.get('risk_score', 0)
        if risk_score >= 80:
            severity = 'critical'
        elif risk_score >= 60:
            severity = 'high'
        elif risk_score >= 40:
            severity = 'medium'
        else:
            severity = 'low'
        
        # Determine status (assume online if recent scan)
        status = 'online' if cve_count > 0 or risk_score > 0 else 'unknown'
        
        # Build merged device record
        merged_device = {
            'id': idx,
            'ip_address': ip,
            'manufacturer': manufacturer,
            'model_number': model,
            'firmware_version': device.get('firmware', 'Unknown') or device.get('firmware_version', 'Unknown'),
            'latitude': latitude,
            'longitude': longitude,
            'country_code': device.get('country_code', 'XX'),
            'country': device.get('country', 'Unknown'),
            'city': device.get('city', 'Unknown'),
            'known_cve_count': cve_count,
            'vulnerabilities_count': cve_count,
            'breach_probability': prediction.get('prediction_score', 0.0),
            'predicted_risk_level': prediction.get('predicted_risk_level', 'UNKNOWN'),
            'attack_type_prediction': 'unknown',
            'risk_score': risk_score,
            'severity': severity,
            'status': status,
            'rtsp_exposed': pentest.get('rtsp_exposed', False),
            'http_only': pentest.get('http_only', False),
            'outdated_firmware': pentest.get('outdated_firmware', False),
            'default_creds_risk': pentest.get('default_creds_risk', False),
            'issues': pentest.get('issues', [])
        }
        
        merged_devices.append(merged_device)
    
    conn.close()
    return merged_devices


@app.delete("/devices/clear")
def clear_all_devices():
    """
    Clear all devices, scan results, pentest results, and predictions from database.
    Resets the entire dashboard.
    """
    try:
        import sqlite3
        db_path = os.path.join(ROOT_DIR, "database", "cctv.db")
        
        if not os.path.exists(db_path):
            return {
                "status": "success",
                "message": "Database does not exist, nothing to clear",
                "deleted": {
                    "devices": 0,
                    "scan_results": 0,
                    "pentest_results": 0,
                    "predictions": 0
                }
            }
        
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Count records before deletion
        cursor.execute("SELECT COUNT(*) FROM devices")
        device_count = cursor.fetchone()[0]
        
        # Count records before deletion
        try:
            cursor.execute("SELECT COUNT(*) FROM scans")
            scan_count = cursor.fetchone()[0]
        except:
            scan_count = 0
        
        try:
            cursor.execute("SELECT COUNT(*) FROM pentest_results")
            pentest_count = cursor.fetchone()[0]
        except:
            pentest_count = 0
        
        try:
            cursor.execute("SELECT COUNT(*) FROM predictions")
            prediction_count = cursor.fetchone()[0]
        except:
            prediction_count = 0
        
        # Delete all records from all tables
        tables_to_clear = ['devices', 'cves', 'device_vulnerabilities', 'scans', 'pentest_results', 'predictions', 'cve_matches']
        
        for table in tables_to_clear:
            try:
                cursor.execute(f"DELETE FROM {table}")
                cursor.execute(f"DELETE FROM sqlite_sequence WHERE name='{table}'")
            except sqlite3.OperationalError:
                # Table doesn't exist, skip it
                pass
        
        conn.commit()
        conn.close()
        
        print(f"[API] Cleared database: {device_count} devices, {scan_count} scans, {pentest_count} pentests, {prediction_count} predictions")
        
        return {
            "status": "success",
            "message": "All data cleared successfully",
            "deleted": {
                "devices": device_count,
                "scan_results": scan_count,
                "pentest_results": pentest_count,
                "predictions": prediction_count
            }
        }
    except Exception as e:
        print(f"[API ERROR] Failed to clear database: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to clear database: {str(e)}")


@app.get("/devices/{device_id}")
def get_device(device_id: int):
    """
    Get specific device by ID
    """
    devices = fetch_all_devices()
    for device in devices:
        if device.get('id') == device_id:
            return {"status": "success", "device": device}
    return {"status": "error", "message": "Device not found"}


@app.get("/vulnerabilities")
def get_all_vulnerabilities():
    """
    Get all vulnerabilities from CVE matches and device associations
    """
    try:
        import sqlite3
        db_path = os.path.join(ROOT_DIR, "database", "cctv.db")
        
        if not os.path.exists(db_path):
            return []
        
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Try to fetch from cve_matches table (device-CVE associations)
        vulnerabilities = []
        
        try:
            cursor.execute("""
                SELECT 
                    cm.id,
                    cm.device_id,
                    d.ip_address as device_ip,
                    cm.cve_id,
                    c.description,
                    c.cvss_score,
                    c.severity,
                    c.published_date,
                    cm.match_confidence,
                    cm.verified
                FROM cve_matches cm
                LEFT JOIN devices d ON cm.device_id = d.id
                LEFT JOIN cves c ON cm.cve_id = c.cve_id
                ORDER BY c.cvss_score DESC
            """)
            
            rows = cursor.fetchall()
            for row in rows:
                vulnerabilities.append({
                    'id': row['id'],
                    'device_id': row['device_id'],
                    'device_ip': row['device_ip'],
                    'cve_id': row['cve_id'],
                    'description': row['description'] or 'No description available',
                    'cvss_score': row['cvss_score'] or 0.0,
                    'severity': row['severity'] or 'UNKNOWN',
                    'published_date': row['published_date'],
                    'match_confidence': row['match_confidence'],
                    'verified': row['verified']
                })
        except sqlite3.OperationalError:
            # Table might not exist, try alternative approach
            try:
                cursor.execute("""
                    SELECT 
                        id,
                        cve_id,
                        description,
                        cvss_score,
                        severity,
                        published_date
                    FROM cves
                    ORDER BY cvss_score DESC
                    LIMIT 100
                """)
                
                rows = cursor.fetchall()
                for row in rows:
                    vulnerabilities.append({
                        'id': row['id'],
                        'device_id': None,
                        'device_ip': 'N/A',
                        'cve_id': row['cve_id'],
                        'description': row['description'] or 'No description available',
                        'cvss_score': row['cvss_score'] or 0.0,
                        'severity': row['severity'] or 'UNKNOWN',
                        'published_date': row['published_date']
                    })
            except sqlite3.OperationalError:
                pass
        
        conn.close()
        return vulnerabilities
        
    except Exception as e:
        print(f"[API ERROR] Failed to fetch vulnerabilities: {e}")
        return []


@app.get("/devices/{device_id}/vulnerabilities")
def get_device_vulnerabilities(device_id: int):
    """
    Get vulnerabilities for specific device
    """
    pentest = fetch_all_pentest_results()
    devices = fetch_all_devices()
    
    # Find device IP
    device_ip = None
    for device in devices:
        if device.get('id') == device_id:
            device_ip = device.get('ip_address')
            break
    
    if not device_ip:
        return {"status": "error", "message": "Device not found"}
    
    # Find vulnerabilities
    for result in pentest:
        if result.get('ip_address') == device_ip:
            return {
                "status": "success",
                "vulnerabilities": result.get('issues', []),
                "risk_score": result.get('risk_score', 0)
            }
    
    return {"status": "success", "vulnerabilities": [], "risk_score": 0}


@app.get("/devices/{device_id}/predictions")
def get_device_predictions(device_id: int):
    """
    Get ML predictions for specific device
    """
    predictions = fetch_all_predictions()
    devices = fetch_all_devices()
    
    # Find device IP
    device_ip = None
    for device in devices:
        if device.get('id') == device_id:
            device_ip = device.get('ip_address')
            break
    
    if not device_ip:
        return {"status": "error", "message": "Device not found"}
    
    # Find predictions
    for pred in predictions:
        if pred.get('ip_address') == device_ip:
            return {"status": "success", "predictions": pred}
    
    return {"status": "success", "predictions": {}}


@app.get("/devices/{device_id}/recommendations")
def get_device_recommendations(device_id: int):
    """
    Get remediation recommendations for specific device
    """
    # This would query the remediation_recommendations table
    # For now, return generic recommendations
    return {
        "status": "success",
        "recommendations": [
            {
                "priority": "P1",
                "action": "Update firmware to latest version",
                "sla_hours": 24
            },
            {
                "priority": "P2",
                "action": "Change default credentials",
                "sla_hours": 72
            }
        ]
    }


@app.get("/overview")
def get_overview():
    """
    Return a combined view of devices, pentest results, and ML predictions with summary stats.
    The Streamlit dashboard will call this endpoint.
    """
    devices = fetch_all_devices()
    pentest = fetch_all_pentest_results()
    predictions = fetch_all_predictions()
    
    # Calculate summary statistics
    total_devices = len(devices)
    online_devices = sum(1 for d in devices if d.get('status', '').lower() == 'online')
    
    # Count vulnerable devices (those with high/critical severity)
    vulnerable_devices = 0
    critical_severity_count = 0
    
    for device in devices:
        severity = str(device.get('severity', '')).lower()
        if severity in ['critical', 'high']:
            vulnerable_devices += 1
        if severity == 'critical':
            critical_severity_count += 1
    
    # Also check predictions
    for pred in predictions:
        risk_level = str(pred.get('predicted_risk_level', '')).lower()
        if risk_level in ['critical', 'high']:
            vulnerable_devices += 1
        if risk_level == 'critical':
            critical_severity_count += 1
    
    return {
        "devices": devices,
        "pentest_results": pentest,
        "predictions": predictions,
        "total_devices": total_devices,
        "online_devices": online_devices if online_devices > 0 else total_devices,  # Assume online if no status
        "vulnerable_devices": vulnerable_devices,
        "critical_severity_count": critical_severity_count
    }


@app.get("/dashboard/statistics")
def get_dashboard_statistics():
    """
    Return summary statistics for dashboard
    """
    devices = fetch_all_devices()
    predictions = fetch_all_predictions()
    
    # Calculate statistics
    total_devices = len(devices)
    critical_count = 0
    high_count = 0
    medium_count = 0
    low_count = 0
    
    for pred in predictions:
        risk_level = pred.get('predicted_risk_level', '')
        if risk_level == 'CRITICAL':
            critical_count += 1
        elif risk_level == 'HIGH':
            high_count += 1
        elif risk_level == 'MEDIUM':
            medium_count += 1
        elif risk_level == 'LOW':
            low_count += 1
    
    return {
        "status": "success",
        "statistics": {
            "total_devices": total_devices,
            "critical_risk": critical_count,
            "high_risk": high_count,
            "medium_risk": medium_count,
            "low_risk": low_count
        }
    }


@app.get("/dashboard/global-map")
def get_global_map_data():
    """
    Return data for global map visualization
    """
    devices = fetch_all_devices()
    predictions = fetch_all_predictions()
    
    # Merge device and prediction data
    map_data = []
    for device in devices:
        device_ip = device.get('ip_address')
        
        # Find prediction
        pred_data = {}
        for pred in predictions:
            if pred.get('ip_address') == device_ip:
                pred_data = pred
                break
        
        map_data.append({
            "ip": device_ip,
            "manufacturer": device.get('manufacturer', 'Unknown'),
            "model": device.get('model_number', 'Unknown'),
            "latitude": device.get('latitude', 0),
            "longitude": device.get('longitude', 0),
            "risk_level": pred_data.get('predicted_risk_level', 'UNKNOWN'),
            "risk_score": pred_data.get('vulnerability_status', 0)
        })
    
    return {
        "status": "success",
        "count": len(map_data),
        "devices": map_data
    }


# -----------------------
# Real Network Scanning
# -----------------------

@app.post("/scan/ip-range")
def scan_ip_range(request: ScanIPRangeRequest):
    """
    Perform real network scan on specified IP range for CCTV/DVR devices.
    
    Args:
        request: Request containing ip_range in CIDR notation (e.g., "192.168.1.0/24")
        use_cve_api: Whether to fetch real CVE data from NVD API
        
    Returns:
        List of discovered devices with vulnerabilities
    """
    try:
        print(f"[*] Starting real network scan for: {request.ip_range}")
        all_devices = scan_network(request.ip_range, use_cve_api=request.use_cve_api)
        
        # Filter to CCTV devices only
        devices = get_cctv_devices_only(all_devices)
        
        # Store discovered devices in database
        for device in devices:
            # Extract manufacturer for better display
            manufacturer = device.get('manufacturer', 'Unknown')
            model = device.get('model', 'Unknown')
            
            # Create model string with manufacturer
            model_str = f"{manufacturer} {model}" if manufacturer != 'Unknown' else model
            
            # Insert device with all details
            insert_device(
                device["ip"],
                model_str,
                device.get("firmware", "Unknown"),
                f"{device.get('latitude', 0)},{device.get('longitude', 0)}",
                manufacturer=manufacturer,
                device_type=device.get('device_type', 'IP Camera'),
                country=device.get('country', 'Unknown'),
                country_code=device.get('country_code', ''),
                city=device.get('city', 'Unknown')
            )
            
            # Insert scan result
            insert_scan_result(
                device["ip"],
                [f"{p['port']}/{p['protocol']}" for p in device.get('open_ports', [])]
            )
            
            # Calculate and insert pentest result based on vulnerabilities
            vulns = device.get('vulnerabilities', [])
            insert_pentest_result(
                device["ip"],
                [v.get('description', '') for v in vulns],
                device.get('risk_score', 0),
                any('rtsp' in v.get('description', '').lower() for v in vulns),
                any(p['port'] in [80, 8080] for p in device.get('open_ports', [])),
                any('firmware' in v.get('description', '').lower() for v in vulns),
                any('default' in v.get('description', '').lower() for v in vulns)
            )
            
            # Insert CVEs into database
            for vuln in vulns:
                # Handle both 'cve' and 'cve_id' field names
                cve_id = vuln.get('cve_id') or vuln.get('cve', '')
                if cve_id and cve_id.startswith('CVE-'):
                    conn = None
                    try:
                        conn = get_connection()
                        cur = conn.cursor()
                        
                        # Create cves table if not exists
                        cur.execute("""
                            CREATE TABLE IF NOT EXISTS cves (
                                id INTEGER PRIMARY KEY AUTOINCREMENT,
                                cve_id TEXT UNIQUE NOT NULL,
                                description TEXT,
                                cvss_score REAL,
                                severity TEXT,
                                published_date TEXT
                            )
                        """)
                        
                        # Create cve_matches table if not exists
                        cur.execute("""
                            CREATE TABLE IF NOT EXISTS cve_matches (
                                id INTEGER PRIMARY KEY AUTOINCREMENT,
                                device_id INTEGER,
                                cve_id TEXT,
                                UNIQUE(device_id, cve_id)
                            )
                        """)
                        
                        # Insert into cves table
                        cur.execute("""
                            INSERT OR IGNORE INTO cves 
                            (cve_id, description, cvss_score, severity, published_date)
                            VALUES (?, ?, ?, ?, ?)
                        """, (
                            cve_id,
                            vuln.get('description', 'No description'),
                            vuln.get('cvss_score') or vuln.get('cvss', 0.0),
                            vuln.get('severity', 'MEDIUM'),
                            vuln.get('published_date') or vuln.get('published', datetime.now().strftime('%Y-%m-%d'))
                        ))
                        
                        # Get device_id - try both ip_address and ip columns
                        device_id = None
                        try:
                            cur.execute("SELECT id FROM devices WHERE ip_address = ?", (device["ip"],))
                            device_row = cur.fetchone()
                            if device_row:
                                device_id = device_row[0]
                        except:
                            # Try with 'ip' column instead
                            try:
                                cur.execute("SELECT rowid FROM devices WHERE ip = ?", (device["ip"],))
                                device_row = cur.fetchone()
                                if device_row:
                                    device_id = device_row[0]
                            except:
                                pass
                        
                        if device_id:
                            # Insert into cve_matches table
                            cur.execute("""
                                INSERT OR IGNORE INTO cve_matches 
                                (device_id, cve_id)
                                VALUES (?, ?)
                            """, (device_id, cve_id))
                        
                        conn.commit()
                        conn.close()
                        print(f"[+] Inserted CVE {cve_id} with CVSS {vuln.get('cvss_score') or vuln.get('cvss', 0.0)}")
                    except Exception as e:
                        if conn:
                            try:
                                conn.close()
                            except:
                                pass
                        print(f"Error inserting CVE {cve_id}: {str(e)}")
        
        return {
            "status": "success",
            "message": f"Scan completed for {request.ip_range}",
            "total_devices_found": len(all_devices),
            "cctv_devices_found": len(devices),
            "devices": devices
        }
        
    except Exception as e:
        return {
            "status": "error",
            "message": f"Scan failed: {str(e)}",
            "total_devices_found": 0,
            "cctv_devices_found": 0,
            "devices": []
        }


@app.post("/scan/single-ip")
def scan_single_ip_endpoint(request: ScanSingleIPRequest):
    """
    Scan a single IP address for CCTV device
    
    Args:
        request: Request containing single IP address and CVE API flag
        
    Returns:
        Device information if CCTV found
    """
    try:
        print(f"[*] Scanning single IP: {request.ip_address}")
        device = scan_single_ip(request.ip_address, use_cve_api=request.use_cve_api)
        
        if device:
            # Check if it's a CCTV device
            cctv_devices = get_cctv_devices_only([device])
            
            if not cctv_devices:
                return {
                    "status": "info",
                    "message": f"Device found at {request.ip_address} but it's not a CCTV device",
                    "is_cctv": False,
                    "device": device
                }
            
            # Store in database
            manufacturer = device.get('manufacturer', 'Unknown')
            model = device.get('model', 'Unknown')
            model_str = f"{manufacturer} {model}" if manufacturer != 'Unknown' else model
            
            insert_device(
                device["ip"],
                model_str,
                device.get("firmware", "Unknown"),
                f"{device.get('latitude', 0)},{device.get('longitude', 0)}",
                manufacturer=manufacturer,
                device_type=device.get('device_type', 'IP Camera'),
                country=device.get('country', 'Unknown'),
                country_code=device.get('country_code', ''),
                city=device.get('city', 'Unknown')
            )
            
            insert_scan_result(
                device["ip"],
                [f"{p['port']}/{p['protocol']}" for p in device.get('open_ports', [])]
            )
            
            vulns = device.get('vulnerabilities', [])
            insert_pentest_result(
                device["ip"],
                [v.get('description', '') for v in vulns],
                device.get('risk_score', 0),
                any('rtsp' in v.get('description', '').lower() for v in vulns),
                any(p['port'] in [80, 8080] for p in device.get('open_ports', [])),
                any('firmware' in v.get('description', '').lower() for v in vulns),
                any('default' in v.get('description', '').lower() for v in vulns)
            )
            
            # Insert CVEs into database
            for vuln in vulns:
                # Handle both 'cve' and 'cve_id' field names
                cve_id = vuln.get('cve_id') or vuln.get('cve', '')
                if cve_id and cve_id.startswith('CVE-'):
                    conn = None
                    try:
                        conn = get_connection()
                        cur = conn.cursor()
                        
                        # Create cves table if not exists
                        cur.execute("""
                            CREATE TABLE IF NOT EXISTS cves (
                                id INTEGER PRIMARY KEY AUTOINCREMENT,
                                cve_id TEXT UNIQUE NOT NULL,
                                description TEXT,
                                cvss_score REAL,
                                severity TEXT,
                                published_date TEXT
                            )
                        """)
                        
                        # Create cve_matches table if not exists
                        cur.execute("""
                            CREATE TABLE IF NOT EXISTS cve_matches (
                                id INTEGER PRIMARY KEY AUTOINCREMENT,
                                device_id INTEGER,
                                cve_id TEXT,
                                UNIQUE(device_id, cve_id)
                            )
                        """)
                        
                        # Insert into cves table
                        cur.execute("""
                            INSERT OR IGNORE INTO cves 
                            (cve_id, description, cvss_score, severity, published_date)
                            VALUES (?, ?, ?, ?, ?)
                        """, (
                            cve_id,
                            vuln.get('description', 'No description'),
                            vuln.get('cvss_score') or vuln.get('cvss', 0.0),
                            vuln.get('severity', 'MEDIUM'),
                            vuln.get('published_date') or vuln.get('published', datetime.now().strftime('%Y-%m-%d'))
                        ))
                        
                        # Get device_id - try both ip_address and ip columns
                        device_id = None
                        try:
                            cur.execute("SELECT id FROM devices WHERE ip_address = ?", (device["ip"],))
                            device_row = cur.fetchone()
                            if device_row:
                                device_id = device_row[0]
                        except:
                            # Try with 'ip' column instead
                            try:
                                cur.execute("SELECT rowid FROM devices WHERE ip = ?", (device["ip"],))
                                device_row = cur.fetchone()
                                if device_row:
                                    device_id = device_row[0]
                            except:
                                pass
                        
                        if device_id:
                            # Insert into cve_matches table
                            cur.execute("""
                                INSERT OR IGNORE INTO cve_matches 
                                (device_id, cve_id)
                                VALUES (?, ?)
                            """, (device_id, cve_id))
                        
                        conn.commit()
                        conn.close()
                        print(f"[+] Inserted CVE {cve_id} with CVSS {vuln.get('cvss_score') or vuln.get('cvss', 0.0)}")
                    except Exception as e:
                        if conn:
                            try:
                                conn.close()
                            except:
                                pass
                        print(f"Error inserting CVE {cve_id}: {str(e)}")
            
            return {
                "status": "success",
                "message": f"CCTV device found at {request.ip_address}",
                "is_cctv": True,
                "device": device,
                "vulnerabilities": vulns,
                "vulnerability_count": len(vulns),
                "risk_score": device.get('risk_score', 0)
            }
        else:
            return {
                "status": "info",
                "message": f"No device found at {request.ip_address}",
                "is_cctv": False,
                "device": None
            }
            
    except Exception as e:
        return {
            "status": "error",
            "message": f"Scan failed: {str(e)}",
            "is_cctv": False,
            "device": None
        }


@app.post("/upload/vulnerability-dataset")
async def upload_vulnerability_dataset(file: UploadFile = File(...)):
    """
    Upload a custom vulnerability dataset (CSV or JSON)
    Processes and stores devices in database for display
    
    Args:
        file: Uploaded file containing vulnerability data
        
    Returns:
        Status of upload and processing
    """
    try:
        # Read file content
        content = await file.read()
        
        # Determine file type
        filename = file.filename.lower()
        
        devices_data = []
        
        if filename.endswith('.json'):
            # Parse JSON
            try:
                data = json.loads(content.decode('utf-8'))
                
                # Validate and process JSON data
                if isinstance(data, list):
                    devices_data = data
                elif isinstance(data, dict) and 'vulnerabilities' in data:
                    devices_data = data['vulnerabilities']
                elif isinstance(data, dict) and 'devices' in data:
                    devices_data = data['devices']
                else:
                    # Assume it's a single device
                    devices_data = [data]
                
            except json.JSONDecodeError as e:
                raise HTTPException(status_code=400, detail=f"Invalid JSON format: {str(e)}")
                
        elif filename.endswith('.csv'):
            # Parse CSV
            try:
                import csv
                from io import StringIO
                
                csv_data = StringIO(content.decode('utf-8'))
                reader = csv.DictReader(csv_data)
                
                devices_data = list(reader)
                
            except Exception as e:
                raise HTTPException(status_code=400, detail=f"Invalid CSV format: {str(e)}")
        else:
            raise HTTPException(status_code=400, detail="Unsupported file type. Please upload JSON or CSV file")
        
        # Process and insert devices into database
        devices_inserted = 0
        pentest_inserted = 0
        cves_found = []
        manufacturers = {}
        countries = {}
        risk_levels = {'Critical': 0, 'High': 0, 'Medium': 0, 'Low': 0}
        total_vulnerabilities = 0
        open_ports_summary = {}
        
        for device in devices_data:
            try:
                # Extract device information
                device_data = {
                    'ip_address': device.get('ip_address', device.get('ip', f'uploaded_{devices_inserted}')),
                    'manufacturer': device.get('manufacturer', 'Unknown'),
                    'model': device.get('model_number', device.get('model', 'Unknown')),
                    'firmware': device.get('firmware_version', device.get('firmware', 'Unknown')),
                    'device_type': device.get('device_type', 'IP Camera'),
                    'country': device.get('country', 'Unknown'),
                    'country_code': device.get('country_code', 'XX'),
                    'city': device.get('city', 'Unknown'),
                    'latitude': device.get('latitude', 0.0),
                    'longitude': device.get('longitude', 0.0)
                }
                
                # Track statistics
                manufacturer = device_data['manufacturer']
                manufacturers[manufacturer] = manufacturers.get(manufacturer, 0) + 1
                
                country = device_data['country']
                countries[country] = countries.get(country, 0) + 1
                
                # Insert device
                insert_device(**device_data)
                devices_inserted += 1
                
                # Insert pentest results with vulnerabilities
                risk_score = device.get('risk_score', 50)
                pentest_data = {
                    'device_ip': device_data['ip_address'],
                    'rtsp_exposed': device.get('rtsp_exposed', False),
                    'http_only': device.get('http_only', True),
                    'default_creds_risk': device.get('default_creds_risk', False),
                    'outdated_firmware': device.get('outdated_firmware', False),
                    'open_ports_count': len(device.get('open_ports', [])),
                    'risk_score': risk_score
                }
                
                # Categorize risk level
                if risk_score >= 80:
                    risk_levels['Critical'] += 1
                elif risk_score >= 60:
                    risk_levels['High'] += 1
                elif risk_score >= 40:
                    risk_levels['Medium'] += 1
                else:
                    risk_levels['Low'] += 1
                
                # Track open ports
                open_ports = device.get('open_ports', [])
                for port in open_ports:
                    port_str = str(port)
                    open_ports_summary[port_str] = open_ports_summary.get(port_str, 0) + 1
                
                # Add vulnerabilities as issues
                vulnerabilities = device.get('vulnerabilities', [])
                if vulnerabilities:
                    if isinstance(vulnerabilities, list):
                        # Extract CVE IDs or vulnerability names
                        issues = []
                        for vuln in vulnerabilities:
                            if isinstance(vuln, dict):
                                cve_id = vuln.get('cve_id', vuln.get('name', 'Unknown'))
                                issues.append(cve_id)
                                if cve_id.startswith('CVE-'):
                                    cves_found.append({
                                        'cve_id': cve_id,
                                        'severity': vuln.get('severity', 'MEDIUM'),
                                        'cvss_score': vuln.get('cvss_score', 5.0),
                                        'device_ip': device_data['ip_address']
                                    })
                            else:
                                issues.append(str(vuln))
                        pentest_data['issues'] = issues
                        total_vulnerabilities += len(issues)
                    else:
                        pentest_data['issues'] = [str(vulnerabilities)]
                        total_vulnerabilities += 1
                
                insert_pentest_result(**pentest_data)
                pentest_inserted += 1
                
            except Exception as e:
                # Log error but continue processing
                print(f"Error processing device {device.get('ip_address', 'unknown')}: {str(e)}")
                continue
        
        # Save original file for reference
        upload_dir = os.path.join(os.path.dirname(__file__), '..', 'data', 'uploaded_datasets')
        os.makedirs(upload_dir, exist_ok=True)
        
        output_file = os.path.join(upload_dir, f"dataset_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
        with open(output_file, 'w') as f:
            json.dump(devices_data, f, indent=2)
        
        # Calculate average risk score
        avg_risk_score = sum([d.get('risk_score', 50) for d in devices_data]) / len(devices_data) if devices_data else 0
        
        # Get top 5 manufacturers and countries
        top_manufacturers = sorted(manufacturers.items(), key=lambda x: x[1], reverse=True)[:5]
        top_countries = sorted(countries.items(), key=lambda x: x[1], reverse=True)[:5]
        
        # Get top 10 common ports
        top_ports = sorted(open_ports_summary.items(), key=lambda x: x[1], reverse=True)[:10]
        
        return {
            "status": "success",
            "message": "Dataset uploaded and processed successfully",
            "file_info": {
                "filename": file.filename,
                "file_type": "JSON" if filename.endswith('.json') else "CSV",
                "total_records": len(devices_data),
                "saved_to": output_file
            },
            "processing_summary": {
                "devices_inserted": devices_inserted,
                "pentest_results_inserted": pentest_inserted,
                "total_vulnerabilities": total_vulnerabilities,
                "unique_cves": len(cves_found),
                "failed_records": len(devices_data) - devices_inserted
            },
            "risk_analysis": {
                "average_risk_score": round(avg_risk_score, 2),
                "risk_distribution": risk_levels,
                "critical_devices": risk_levels['Critical'],
                "high_risk_devices": risk_levels['High']
            },
            "geographical_distribution": {
                "total_countries": len(countries),
                "top_countries": [{"country": c, "count": count} for c, count in top_countries]
            },
            "device_analysis": {
                "total_manufacturers": len(manufacturers),
                "top_manufacturers": [{"manufacturer": m, "count": count} for m, count in top_manufacturers]
            },
            "network_analysis": {
                "total_unique_ports": len(open_ports_summary),
                "top_open_ports": [{"port": p, "count": count} for p, count in top_ports]
            },
            "vulnerability_details": {
                "cves_found": cves_found[:20] if cves_found else [],  # First 20 CVEs
                "total_cves": len(cves_found)
            }
        }
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@app.post("/scan/by-manufacturer")
def scan_by_manufacturer(request: ScanManufacturerRequest):
    """
    Scan network and filter by manufacturer
    
    Args:
        request: Request containing manufacturer name and ip_range
        
    Returns:
        Devices matching the manufacturer
    """
    try:
        all_devices = scan_network(request.ip_range)
        filtered = [d for d in all_devices if request.manufacturer.lower() in d.get('manufacturer', '').lower()]
        
        return {
            "status": "success",
            "manufacturer": request.manufacturer,
            "devices_found": len(filtered),
            "devices": filtered
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e),
            "devices": []
        }


@app.post("/scan/by-country")
def scan_by_country(request: ScanCountryRequest):
    """
    Scan devices by country (would need GeoIP database in production)
    For now, returns simulated data
    """
    # This would need GeoIP integration
    return {
        "status": "info",
        "message": "Country-based scanning requires GeoIP database",
        "country_code": request.country_code,
        "devices": []
    }


# -----------------------
# ML prediction trigger
# -----------------------

@app.post("/ml/predict/all")
def predict_for_all_devices():
    """
    Run the ML model for all devices that have pentest results,
    store predictions in DB, and return them.
    """
    preds = predict_and_store_for_all_devices(model_version=MODEL_VERSION)
    return {
        "message": "ML predictions generated.",
        "count": len(preds),
        "predictions": preds,
    }


# -----------------------
# Scheduled Scans Endpoints
# -----------------------

@app.get("/scans/history")
def get_scan_history():
    """Get all historical scans"""
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT id, ip_address, ports_found, scan_date 
            FROM scans 
            ORDER BY scan_date DESC 
            LIMIT 100
        """)
        rows = cur.fetchall()
        conn.close()
        
        scans = []
        for row in rows:
            scans.append({
                "id": row[0],
                "ip_address": row[1],
                "ports_found": row[2].split(',') if row[2] else [],
                "scan_date": row[3],
                "status": "Completed"
            })
        
        return scans
    except Exception as e:
        return []


@app.get("/scans/scheduled")
def get_scheduled_scans():
    """Get all scheduled scans"""
    try:
        conn = get_connection()
        cur = conn.cursor()
        
        # Create table if not exists
        cur.execute("""
            CREATE TABLE IF NOT EXISTS scheduled_scans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                schedule_id TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                scan_type TEXT NOT NULL,
                target TEXT NOT NULL,
                frequency TEXT NOT NULL,
                start_time TEXT,
                next_run TEXT,
                status TEXT DEFAULT 'active',
                enable_cve BOOLEAN DEFAULT 1,
                enable_notifications BOOLEAN DEFAULT 0,
                notification_email TEXT,
                max_duration INTEGER DEFAULT 30,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        cur.execute("""
            SELECT schedule_id, name, scan_type, target, frequency, start_time, 
                   next_run, status, enable_cve, enable_notifications, 
                   notification_email, max_duration, created_at
            FROM scheduled_scans 
            WHERE status = 'active'
            ORDER BY next_run ASC
        """)
        
        rows = cur.fetchall()
        conn.close()
        
        scheduled_scans = []
        for row in rows:
            scheduled_scans.append({
                "schedule_id": row[0],
                "name": row[1],
                "scan_type": row[2],
                "target": row[3],
                "frequency": row[4],
                "start_time": row[5],
                "next_run": row[6],
                "status": row[7],
                "enable_cve": bool(row[8]),
                "enable_notifications": bool(row[9]),
                "notification_email": row[10],
                "max_duration": row[11],
                "created_at": row[12]
            })
        
        return scheduled_scans
    except Exception as e:
        print(f"Error fetching scheduled scans: {str(e)}")
        return []


@app.post("/scans/schedule")
def create_scheduled_scan(request: dict):
    """Create a new scheduled scan"""
    try:
        conn = get_connection()
        cur = conn.cursor()
        
        # Create table if not exists
        cur.execute("""
            CREATE TABLE IF NOT EXISTS scheduled_scans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                schedule_id TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                scan_type TEXT NOT NULL,
                target TEXT NOT NULL,
                frequency TEXT NOT NULL,
                start_time TEXT,
                next_run TEXT,
                status TEXT DEFAULT 'active',
                enable_cve BOOLEAN DEFAULT 1,
                enable_notifications BOOLEAN DEFAULT 0,
                notification_email TEXT,
                max_duration INTEGER DEFAULT 30,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Generate schedule_id
        schedule_id = "schedule_" + datetime.now().strftime('%Y%m%d%H%M%S')
        
        # Calculate next run time
        from datetime import timedelta
        now = datetime.now()
        start_time_str = request.get('start_time', '00:00')
        
        # Parse start time
        try:
            hour, minute = map(int, start_time_str.split(':'))
            next_run = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
            
            # If the time has passed today, schedule for next occurrence
            if next_run <= now:
                frequency = request.get('frequency', 'Daily')
                if frequency == 'Hourly':
                    next_run = now + timedelta(hours=1)
                elif frequency == 'Daily':
                    next_run += timedelta(days=1)
                elif frequency == 'Weekly':
                    next_run += timedelta(weeks=1)
                elif frequency == 'Monthly':
                    next_run += timedelta(days=30)
        except:
            next_run = now + timedelta(hours=1)
        
        next_run_str = next_run.strftime('%Y-%m-%d %H:%M:%S')
        
        # Insert scheduled scan
        cur.execute("""
            INSERT INTO scheduled_scans 
            (schedule_id, name, scan_type, target, frequency, start_time, next_run,
             enable_cve, enable_notifications, notification_email, max_duration)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            schedule_id,
            request.get('name', 'Unnamed Scan'),
            request.get('scan_type', 'Network Range'),
            request.get('target', ''),
            request.get('frequency', 'Daily'),
            start_time_str,
            next_run_str,
            request.get('enable_cve', True),
            request.get('enable_notifications', False),
            request.get('notification_email'),
            request.get('max_duration', 30)
        ))
        
        conn.commit()
        conn.close()
        
        return {
            "status": "success",
            "message": "Scheduled scan created successfully",
            "schedule_id": schedule_id,
            "next_run": next_run_str
        }
    except Exception as e:
        print(f"Error creating scheduled scan: {str(e)}")
        return {
            "status": "error",
            "message": str(e)
        }


@app.delete("/scans/scheduled/{schedule_id}")
def delete_scheduled_scan(schedule_id: str):
    """Delete a scheduled scan"""
    try:
        conn = get_connection()
        cur = conn.cursor()
        
        # Update status to 'deleted' instead of actually deleting
        cur.execute("""
            UPDATE scheduled_scans 
            SET status = 'deleted', updated_at = CURRENT_TIMESTAMP
            WHERE schedule_id = ?
        """, (schedule_id,))
        
        conn.commit()
        conn.close()
        
        return {
            "status": "success",
            "message": f"Scheduled scan {schedule_id} deleted"
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }


# Alias for manufacturer scan
@app.post("/scan/manufacturer")
def scan_manufacturer_alias(request: dict):
    """Alias for /scan/by-manufacturer"""
    from pydantic import BaseModel
    
    class Req(BaseModel):
        manufacturer: str
        ip_range: str = "192.168.1.0/24"
    
    req = Req(**request)
    return scan_by_manufacturer(ScanManufacturerRequest(
        manufacturer=req.manufacturer,
        ip_range=req.ip_range
    ))



# -----------------------
# PDF Export Endpoint
# -----------------------
@app.get("/export/pdf-report")
def export_pdf_report():
    """
    Generate and export comprehensive PDF report
    
    Returns:
        PDF file with complete vulnerability assessment
    """
    try:
        # Fetch all data from database
        devices = fetch_all_devices()
        pentest_results = fetch_all_pentest_results()
        predictions = fetch_all_predictions()
        
        # Prepare data structure for PDF generator
        report_data = {
            'metadata': {
                'report_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'scan_type': 'Comprehensive VAPT Assessment',
                'input_source': f'{len(devices)} devices scanned'
            },
            'devices': [],
            'vulnerabilities': [],
            'summary': {
                'total_devices': len(devices),
                'total_vulnerabilities': 0,
                'critical_count': 0,
                'high_count': 0,
                'medium_count': 0,
                'low_count': 0,
                'average_risk_score': 0,
                'highest_risk_device': {}
            },
            'generate_charts': True
        }
        
        # Process devices
        max_risk_score = 0
        total_risk = 0
        
        for device in devices:
            device_data = {
                'ip_address': device.get('ip_address', 'N/A'),
                'manufacturer': device.get('manufacturer', 'Unknown'),
                'model': device.get('model', 'Unknown'),
                'firmware': device.get('firmware', 'Unknown'),
                'risk_score': 0,
                'country': device.get('country', 'Unknown')
            }
            
            # Find pentest results for this device
            device_ip = device.get('ip_address')
            device_pentests = [p for p in pentest_results if p.get('device_ip') == device_ip]
            
            if device_pentests:
                # Calculate risk score from pentest data
                pentest = device_pentests[0]
                risk_factors = []
                
                if pentest.get('rtsp_exposed'):
                    risk_factors.append(20)
                if pentest.get('http_only'):
                    risk_factors.append(15)
                if pentest.get('outdated_firmware'):
                    risk_factors.append(25)
                if pentest.get('default_creds_risk'):
                    risk_factors.append(40)
                
                risk_score = sum(risk_factors)
                device_data['risk_score'] = min(risk_score, 100)
                total_risk += device_data['risk_score']
                
                # Track highest risk device
                if device_data['risk_score'] > max_risk_score:
                    max_risk_score = device_data['risk_score']
                    report_data['summary']['highest_risk_device'] = {
                        'ip': device_ip,
                        'risk_score': device_data['risk_score'],
                        'manufacturer': device_data['manufacturer'],
                        'vuln_count': len(pentest.get('vulnerabilities', []))
                    }
                
                # Process vulnerabilities
                vulnerabilities = pentest.get('vulnerabilities', [])
                if isinstance(vulnerabilities, list):
                    for vuln in vulnerabilities:
                        if isinstance(vuln, str):
                            # Simple string vulnerability
                            vuln_data = {
                                'device_ip': device_ip,
                                'cve_id': 'N/A',
                                'severity': 'MEDIUM',
                                'cvss_score': 5.0,
                                'description': vuln
                            }
                        else:
                            # Structured vulnerability
                            severity = vuln.get('severity', 'MEDIUM').upper()
                            vuln_data = {
                                'device_ip': device_ip,
                                'cve_id': vuln.get('cve_id', vuln.get('cve', 'N/A')),
                                'severity': severity,
                                'cvss_score': vuln.get('cvss_score', vuln.get('cvss', 5.0)),
                                'description': vuln.get('description', vuln.get('name', 'Unknown'))
                            }
                        
                        report_data['vulnerabilities'].append(vuln_data)
                        report_data['summary']['total_vulnerabilities'] += 1
                        
                        # Count by severity
                        severity = vuln_data['severity']
                        if severity == 'CRITICAL':
                            report_data['summary']['critical_count'] += 1
                        elif severity == 'HIGH':
                            report_data['summary']['high_count'] += 1
                        elif severity == 'MEDIUM':
                            report_data['summary']['medium_count'] += 1
                        else:
                            report_data['summary']['low_count'] += 1
            
            report_data['devices'].append(device_data)
        
        # Calculate averages
        if len(devices) > 0:
            report_data['summary']['average_risk_score'] = total_risk / len(devices)
            
            # Calculate percentages
            total_vulns = report_data['summary']['total_vulnerabilities']
            if total_vulns > 0:
                report_data['summary']['critical_percentage'] = (report_data['summary']['critical_count'] / total_vulns) * 100
                report_data['summary']['high_percentage'] = (report_data['summary']['high_count'] / total_vulns) * 100
                report_data['summary']['medium_percentage'] = (report_data['summary']['medium_count'] / total_vulns) * 100
                report_data['summary']['low_percentage'] = (report_data['summary']['low_count'] / total_vulns) * 100
        
        # Generate PDF
        pdf_generator = PDFReportGenerator()
        pdf_bytes = pdf_generator.generate_report(report_data)
        
        # Return PDF as response
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=CCTV_VAPT_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            }
        )
        
    except Exception as e:
        print(f"Error generating PDF: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to generate PDF: {str(e)}")



# -----------------------
# Global CCTV Map Search
# -----------------------

@app.post("/map/search")
def search_global_cctv_map(request: GlobalMapSearchRequest):
    """
    Search for CCTV devices globally using Shodan API.
    
    Args:
        request: Search parameters (location, model, vendor, port, severity, max_results)
        
    Returns:
        Map data with device markers, coordinates, and summary statistics
    """
    try:
        print(f"\n[API] ===== Global CCTV Map Search Started =====")
        print(f"[API] Request Parameters:")
        print(f"  - Location: {request.location}")
        print(f"  - Model: {request.model}")
        print(f"  - Vendor: {request.vendor}")
        print(f"  - Port: {request.port}")
        print(f"  - Severity: {request.severity}")
        print(f"  - Max Results: {request.max_results}")
        
        # Initialize global map scanner
        print(f"[API] Initializing scanner...")
        scanner = get_global_map_scanner()
        print(f"[API] Scanner initialized successfully")
        
        # Search devices
        devices = []
        if request.location:
            print(f"[API] Searching by location: {request.location}")
            devices = scanner.search_by_location(
                location=request.location,
                model=request.model,
                vendor=request.vendor,
                port=request.port,
                max_results=request.max_results
            )
        elif request.model:
            print(f"[API] Searching by model: {request.model}")
            devices = scanner.search_by_model(
                model=request.model,
                country=None,
                vendor=request.vendor,
                max_results=request.max_results
            )
        elif request.vendor:
            # Search with vendor only
            print(f"[API] Searching by vendor: {request.vendor}")
            devices = scanner.search_by_model(
                model=None,
                country=None,
                vendor=request.vendor,
                max_results=request.max_results
            )
        else:
            # No filters - do a generic CCTV search
            print(f"[API] Searching generic CCTV devices")
            devices = scanner.scanner.search_devices(
                country=None,
                vendor=None,
                model=None,
                max_results=request.max_results
            )
            # Add risk scoring
            for device in devices:
                device['risk_score'] = scanner._calculate_risk_score(device)
                device['cve_count'] = len(device.get('scan_results', {}).get('vulns', []))
                device['severity'] = scanner._determine_severity(device['risk_score'])
        
        print(f"[API] Search completed - Found {len(devices)} devices")
        
        # Apply severity filter
        if request.severity:
            print(f"[API] Applying severity filter: {request.severity}")
            devices = scanner.filter_devices(devices, severity=request.severity)
            print(f"[API] After filter: {len(devices)} devices")
        
        # Prepare map data
        print(f"[API] Preparing map data...")
        map_data = scanner.prepare_map_data(devices)
        print(f"[API] Map data prepared:")
        print(f"  - Total devices: {len(devices)}")
        print(f"  - Devices with coordinates: {len(map_data.get('markers', []))}")
        print(f"  - Summary: {map_data.get('summary', {})}")
        response_data = {
            "status": "success",
            "map_data": map_data,
            "query": {
                "location": request.location,
                "model": request.model,
                "vendor": request.vendor,
                "port": request.port,
                "severity": request.severity,
                "max_results": request.max_results
            }
        }
        
        print(f"[API] ===== Search Completed Successfully =====")
        print(f"[API] Returning {len(map_data.get('markers', []))} markers to frontend\n")
        
        return response_data
        
    except Exception as e:
        print(f"Error searching global CCTV map: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to search global map: {str(e)}")


@app.get("/map/api-info")
def get_shodan_api_info():
    """Get Shodan API account information."""
    try:
        scanner = get_global_map_scanner()
        info = scanner.get_api_info()
        return {
            "status": "success",
            "api_info": info
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get API info: {str(e)}")


@app.get("/map/test-query")
async def test_shodan_query(
    country: str = "IN",
    vendor: str = None,
    model: str = None
):
    """Test Shodan query without full search."""
    try:
        scanner = get_global_map_scanner()
        
        # Build query
        from scanners.shodan_scanner import ShodanScanner
        temp_scanner = ShodanScanner(scanner.api_key)
        query = temp_scanner.build_cctv_query(country, vendor, model)
        
        # Try to get count only
        try:
            results = temp_scanner.api.search(query, page=1)
            total = results.get('total', 0)
            matches = len(results.get('matches', []))
            
            return {
                "status": "success",
                "query": query,
                "total_available": total,
                "first_page_results": matches,
                "message": f"Found {total} total results" if total > 0 else "No results found - try broader search"
            }
        except Exception as e:
            return {
                "status": "error",
                "query": query,
                "error": str(e),
                "suggestions": [
                    "Try removing model filter",
                    "Use different vendor",
                    "Verify country code (e.g., IN, US, GB)",
                    "Check API key has query credits"
                ]
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Test failed: {str(e)}")


# -----------------------
# Run server
# -----------------------
    except Exception as e:
        print(f"Error generating PDF: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to generate PDF: {str(e)}")


# -----------------------
# Run server
# -----------------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
