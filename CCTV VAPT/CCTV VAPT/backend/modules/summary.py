"""Dashboard summary aggregation."""

from datetime import datetime, timezone

from core.db import get_database
from utils.serializers import serialize_many
from . import cve_service


async def build_summary() -> dict:
    db = await get_database()
    details = await db.Details.find().to_list(None)

    total_devices = len(details)
    vulnerable_devices = len([d for d in details if d.get("vuln_count", 0) > 0])
    critical_findings = len([d for d in details if d.get("vuln_count", 0) >= 20])

    # Severity breakdown based on vuln_count
    severity_breakdown = {
        "Critical": len([d for d in details if d.get("vuln_count", 0) >= 20]),
        "High": len([d for d in details if 10 <= d.get("vuln_count", 0) < 20]),
        "Medium": len([d for d in details if 5 <= d.get("vuln_count", 0) < 10]),
        "Low": len([d for d in details if 0 < d.get("vuln_count", 0) < 5]),
        "Safe": len([d for d in details if d.get("vuln_count", 0) == 0]),
    }

    # Calculate real port distribution from device data
    port_counts = {}
    for d in details:
        port = d.get("port")
        if port:
            port_counts[port] = port_counts.get(port, 0) + 1
    
    # Get top ports with service names
    common_ports = {
        80: "HTTP", 443: "HTTPS", 554: "RTSP", 8000: "HTTP-Alt",
        8080: "HTTP-Proxy", 8081: "HTTP-Alt", 8888: "HTTP-Alt",
        9000: "Admin", 37777: "DVR", 34567: "DVR"
    }
    
    open_ports_detail = []
    for port, count in sorted(port_counts.items(), key=lambda x: x[1], reverse=True)[:10]:
        service = common_ports.get(port, f"Port-{port}")
        open_ports_detail.append({
            "port": port,
            "service": service,
            "count": count,
            "latency": 5 + (count % 15)  # Simulated latency
        })
    
    open_ports = len(port_counts)
    
    # Calculate breach probability based on vulnerability distribution
    if total_devices > 0:
        breach_probability_avg = int(
            (vulnerable_devices / total_devices) * 100 * 0.8 +
            (critical_findings / max(total_devices, 1)) * 100 * 0.2
        )
    else:
        breach_probability_avg = 0

    # Get firmware versions distribution
    firmware_versions = {}
    for d in details:
        version = d.get("version") or d.get("product", "Unknown")
        if version and version != "Unknown":
            firmware_versions[version] = firmware_versions.get(version, 0) + 1
    
    # Get most common firmware
    most_common_firmware = sorted(firmware_versions.items(), key=lambda x: x[1], reverse=True)
    firmware_info = {
        "version": most_common_firmware[0][0] if most_common_firmware else "Unknown",
        "count": most_common_firmware[0][1] if most_common_firmware else 0,
        "patch_available": True,
        "recommended": "Latest",
        "distribution": dict(list(most_common_firmware)[:5])  # Top 5 versions
    }

    # Calculate RTSP/ONVIF stats (port 554 is typically RTSP)
    rtsp_devices = [d for d in details if d.get("port") == 554]
    rtsp_count = len(rtsp_devices)
    
    rtsp_info = {
        "authenticated": False,
        "snapshot_leak": True,
        "stream_url": "rtsp://camera/stream",
        "preview_url": "",
        "total_rtsp_devices": rtsp_count,
        "vulnerable_rtsp": len([d for d in rtsp_devices if d.get("vuln_count", 0) > 0])
    }
    
    onvif_info = {
        "secure": False,
        "auth": "Digest",
        "profiles": 3,
        "misconfig": "Anonymous profile",
        "total_devices": rtsp_count  # Approximate
    }

    # Get vulnerabilities
    last_vulns = await db.vulnerabilities.find().sort("timestamp", -1).to_list(50)
    serialized_vulns = serialize_many(last_vulns)

    recent_cves = await cve_service.list_recent_cves(5)
    
    # Add CVE mapping from device data
    cves_from_devices = []
    for d in details:
        if d.get("vulnerabilities"):
            cves_from_devices.append({
                "device_id": str(d.get("_id")),
                "ip": d.get("ip_address"),
                "cves": d.get("vulnerabilities"),
                "count": d.get("vuln_count", 0)
            })

    return {
        "total_devices": total_devices,
        "vulnerable_devices": vulnerable_devices,
        "critical_findings": critical_findings,
        "open_ports": open_ports,
        "breach_probability_avg": breach_probability_avg,
        "last_updated": datetime.now(timezone.utc),
        "severity_breakdown": severity_breakdown,
        "vulnerabilities": serialized_vulns,
        "open_ports_detail": open_ports_detail,
        "rtsp": rtsp_info,
        "onvif": onvif_info,
        "firmware": firmware_info,
        "recent_cves": recent_cves,
        "cves": cves_from_devices[:20],  # Top 20 devices with CVEs
    }


async def get_scan_history(limit: int = 25) -> list[dict]:
    db = await get_database()
    scans = (
        await db.scan_results.find()
        .sort("run_at", -1)
        .limit(limit)
        .to_list(limit)
    )
    return serialize_many(scans)
