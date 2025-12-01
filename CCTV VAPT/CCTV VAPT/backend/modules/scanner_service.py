"""High-level scanner orchestration."""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from scanners import (
    nmap_scanner,
    rtsp_scanner,
    onvif_scanner,
    firmware_analyzer,
    cve_mapper,
    exploitation_path_generator,
)

COMMON_PORTS = [22, 23, 80, 443, 554, 8000, 8080, 8899]


def _build_vulnerability(test_id: str, name: str, severity: str, description: str, evidence: Dict[str, Any]):
    return {
        "test_id": test_id,
        "name": name,
        "severity": severity,
        "description": description,
        "result": "FAIL",
        "owasp_mapping": "A04:2021 – Insecure Design",
        "cctv_top10": "CCTV-01",
        "tools": ["auto-engine"],
        "evidence": evidence,
    }


async def execute_full_scan(device: dict) -> dict:
    """Execute a full scan on a device (legacy function)."""
    ip = device["ip"]
    vendor = device.get("vendor", "Unknown Vendor")
    model = device.get("model", "Unknown Model")
    firmware_version = device.get("firmware_version", "0.0.0")

    port_scan = await nmap_scanner.run_port_scan(ip, COMMON_PORTS)
    default_creds = await rtsp_scanner.check_default_credentials(ip)
    rtsp = await rtsp_scanner.test_rtsp_stream(ip)
    onvif = await onvif_scanner.probe_onvif(ip)
    firmware = await firmware_analyzer.analyze_firmware(vendor, model, firmware_version)
    cves = (await cve_mapper.map_cves(model, firmware_version)).dict()
    configuration = {
        "weak_protocols": [svc["service"] for svc in port_scan["ports"] if svc["service"] in ("telnet", "rtsp")],
        "open_ports": [svc for svc in port_scan["ports"] if svc["state"] == "open"],
    }

    vulnerabilities: List[dict] = []

    if default_creds["default_credentials_present"]:
        vulnerabilities.append(
            _build_vulnerability(
                "TC-RTSP-001",
                "Default Credentials",
                "Critical",
                "RTSP endpoint responds to known default credentials.",
                {"url": default_creds["evidence"]},
            )
        )

    if any(svc["port"] == 23 and svc["state"] == "open" for svc in port_scan["ports"]):
        vulnerabilities.append(
            _build_vulnerability(
                "TC-TELNET-002",
                "Telnet Service Exposed",
                "High",
                "Legacy Telnet service exposed on WAN.",
                {"port": 23},
            )
        )

    if onvif["misconfiguration"]:
        vulnerabilities.append(
            _build_vulnerability(
                "TC-ONVIF-010",
                "ONVIF Misconfiguration",
                "High",
                "ONVIF service allows anonymous profile enumeration.",
                {"details": onvif["details"]},
            )
        )

    if firmware["upgrade_available"]:
        vulnerabilities.append(
            _build_vulnerability(
                "TC-FW-007",
                "Outdated Firmware",
                "Medium",
                "Firmware age exceeds recommended lifecycle.",
                {"current": firmware["version"], "recommended": firmware["recommended_version"]},
            )
        )

    if rtsp["snapshot_leak"]:
        vulnerabilities.append(
            _build_vulnerability(
                "TC-RTSP-005",
                "Snapshot Leak",
                "High",
                "Unauthenticated snapshot retrieval possible.",
                {"evidence": "Snapshot endpoint accessible without auth"},
            )
        )

    exploitation = await exploitation_path_generator.build_exploitation_path(vulnerabilities)

    return {
        "device_id": str(device["_id"]),
        "ip": ip,
        "vendor": vendor,
        "model": model,
        "run_at": datetime.now(timezone.utc),
        "port_scan": port_scan,
        "default_credentials": default_creds,
        "rtsp": rtsp,
        "onvif": onvif,
        "firmware": firmware,
        "cve_map": cves,
        "configuration": configuration,
        "vulnerabilities": vulnerabilities,
        "exploitation_path": exploitation,
    }


# ============================================================================
# NEW: Orchestrated Scan Functions for ML Integration
# ============================================================================


async def orchestrate_full_scan(
    ip_range: Optional[str] = None,
    vendor_filter: Optional[str] = None,
    model_filter: Optional[str] = None,
    max_devices: int = 100,
    mode: str = "local",
    country_filter: Optional[str] = None
) -> dict:
    """
    Orchestrate a complete scan workflow.
    
    Steps:
    - GLOBAL mode: Use Shodan API for worldwide device discovery
    - LOCAL mode: Use Nmap for local network scanning
    
    Args:
        ip_range: IP range for local scanning (CIDR or single IP)
        vendor_filter: Filter by vendor name
        model_filter: Filter by model name
        max_devices: Maximum number of devices to scan
        mode: 'global' or 'local'
        country_filter: Filter by country (global mode only)
    
    Returns:
        Dictionary with discovered devices
    """
    import logging
    logger = logging.getLogger(__name__)
    
    devices = []
    
    if mode == "global":
        # GLOBAL MODE: Use real Shodan API
        logger.info(f"Starting GLOBAL scan via Shodan (country: {country_filter}, max: {max_devices})")
        
        try:
            from scanners.shodan_scanner import get_shodan_scanner
            
            shodan_scanner = get_shodan_scanner()
            
            # Search Shodan for CCTV/DVR devices
            shodan_devices = await shodan_scanner.search_devices(
                country=country_filter,
                vendor=vendor_filter,
                model=model_filter,
                max_results=max_devices
            )
            
            logger.info(f"Shodan returned {len(shodan_devices)} devices")
            
            # Convert Shodan results to our device format
            for shodan_device in shodan_devices:
                # Map CVEs
                from utils.cve_matcher import map_product_to_cves
                cve_data = await map_product_to_cves(
                    shodan_device.get('product', 'Unknown'),
                    shodan_device.get('version', 'Unknown')
                )
                
                # Build device object
                device = {
                    'ip_address': shodan_device.get('ip_address'),
                    'port': shodan_device.get('port'),
                    'product': shodan_device.get('product'),
                    'version': shodan_device.get('version'),
                    'os': shodan_device.get('os'),
                    'country': shodan_device.get('country'),
                    'city': shodan_device.get('city'),
                    'latitude': shodan_device.get('latitude'),
                    'longitude': shodan_device.get('longitude'),
                    'isp': shodan_device.get('isp'),
                    'scan_results': shodan_device.get('scan_results', {}),
                    'vulnerabilities': cve_data,
                }
                
                devices.append(device)
            
        except Exception as e:
            logger.error(f"Shodan scan failed: {e}")
            raise Exception(f"Global scan failed: {str(e)}")
    
    else:
        # LOCAL MODE: Use real Nmap scanning
        logger.info(f"Starting LOCAL scan via Nmap (range: {ip_range}, max: {max_devices})")
        
        # Step 1: Parse IP range and generate target IPs
        target_ips = parse_ip_range(ip_range) if ip_range else ["192.168.1.1"]  # Default
        target_ips = target_ips[:max_devices]  # Limit
        
        logger.info(f"Scanning {len(target_ips)} IP addresses")
        
        # Step 2: Scan each IP
        for idx, ip in enumerate(target_ips):
            try:
                logger.info(f"Scanning {idx + 1}/{len(target_ips)}: {ip}")
                device = await scan_single_device(ip, mode="local")
                
                # Only add if device is up and has open ports
                if device and device.get('scan_results', {}).get('open_ports_count', 0) > 0:
                    # Apply filters
                    if vendor_filter and vendor_filter.lower() not in device.get("product", "").lower():
                        continue
                    if model_filter and model_filter.lower() not in device.get("product", "").lower():
                        continue
                    
                    devices.append(device)
                    logger.info(f"Device found at {ip}: {device.get('product')}")
                
            except Exception as e:
                logger.warning(f"Error scanning {ip}: {e}")
                continue
        
        logger.info(f"Local scan complete: {len(devices)} devices found")
    
    return {"devices": devices}


async def scan_single_device(ip: str, mode: str = "local", city_data: Optional[dict] = None) -> dict:
    """Scan a single device and return complete data.
    
    Args:
        ip: IP address to scan
        mode: 'local' or 'global'
        city_data: City information for global mode (optional)
    
    Returns:
        Device information dictionary or None if device is down
    """
    import logging
    logger = logging.getLogger(__name__)
    
    # LOCAL MODE: Use real Nmap scanning
    from scanners.nmap_scanner import get_nmap_scanner
    from scanners.onvif_scanner import get_onvif_scanner
    
    nmap_scanner = get_nmap_scanner()
    onvif_scanner = get_onvif_scanner()
    
    # 1. Nmap port scan
    logger.debug(f"Running Nmap scan on {ip}")
    nmap_result = await nmap_scanner.run_port_scan(ip)
    
    # Check if host is up
    if nmap_result.get('state') != 'up':
        logger.debug(f"Host {ip} is down")
        return None
    
    open_ports = [p["port"] for p in nmap_result.get("ports", []) if p["state"] == "open"]
    
    if not open_ports:
        logger.debug(f"No open ports on {ip}")
        return None
    
    logger.info(f"Found {len(open_ports)} open ports on {ip}: {open_ports}")
    
    # 2. Extract product/version from Nmap results
    product = "Unknown Camera"
    version = "Unknown"
    
    for port_info in nmap_result.get("ports", []):
        if port_info.get("state") == "open":
            if port_info.get("product"):
                product = port_info["product"]
                version = port_info.get("version", "Unknown")
                break
    
    # 3. ONVIF probe if port 80/8080 open
    onvif_data = {}
    if 80 in open_ports or 8080 in open_ports:
        try:
            logger.debug(f"Probing ONVIF on {ip}")
            onvif_data = await onvif_scanner.probe_onvif(ip, 80)
            
            # Update product info from ONVIF if available
            if onvif_data.get('onvif_detected') and onvif_data.get('manufacturer') != 'Unknown':
                product = f"{onvif_data['manufacturer']} {onvif_data.get('model', 'Camera')}"
                logger.info(f"ONVIF device detected: {product}")
        except Exception as e:
            logger.debug(f"ONVIF probe failed: {e}")
    
    # 4. Map CVEs
    from utils.cve_matcher import map_product_to_cves
    cve_data = await map_product_to_cves(product, version)
    
    # 5. Determine protocol
    protocol = "http"
    if 554 in open_ports:
        protocol = "rtsp"
    elif 37777 in open_ports:
        protocol = "dvr"
    
    # 6. Build device object
    device = {
        "ip_address": ip,
        "port": 554 if 554 in open_ports else (open_ports[0] if open_ports else 80),
        "product": product,
        "version": version,
        "os": nmap_result.get("os_guess", "Unknown"),
        "country": "Unknown",  # Would need GeoIP lookup
        "city": "Unknown",
        "latitude": None,
        "longitude": None,
        "isp": "Unknown",
        "hostnames": nmap_result.get("hostnames", []),
        
        "scan_results": {
            "open_ports": open_ports,
            "open_ports_count": len(open_ports),
            "services": [p.get("service", "unknown") for p in nmap_result.get("ports", []) if p.get("state") == "open"],
            "firmware_age_days": 365,  # Would need firmware analysis
            "default_password": False,  # Would need credential testing
            "encryption_enabled": 443 in open_ports or 8443 in open_ports,
            "shodan_exposure": 0.5,  # Default
            "failed_login_count": 0,
            "traffic_anomaly_score": 0.0,
            "protocol": protocol,
            "tags": ["camera"] if "camera" in product.lower() else ["dvr"] if "dvr" in product.lower() else [],
            "onvif_detected": onvif_data.get('onvif_detected', False),
            "onvif_auth": onvif_data.get('auth_strength', 'unknown'),
        },
        
        "vulnerabilities": cve_data
    }
    
    return device






def parse_ip_range(ip_range: str) -> list[str]:
    """Parse IP range (CIDR or single IP) into list of IPs."""
    import ipaddress
    
    try:
        if "/" in ip_range:
            # CIDR notation
            network = ipaddress.ip_network(ip_range, strict=False)
            return [str(ip) for ip in network.hosts()][:100]  # Limit to 100
        else:
            # Single IP
            return [ip_range]
    except:
        return []
