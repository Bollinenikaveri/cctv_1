"""Feature extraction from scan artifacts."""

from typing import Dict, Any


def from_scan(scan: Dict[str, Any]) -> Dict[str, Any]:
    open_ports = [p for p in scan.get("port_scan", {}).get("ports", []) if p["state"] == "open"]
    weak_protocols = [
        svc["service"] for svc in open_ports if svc["service"] in {"telnet", "rtsp", "ftp", "http"}
    ]
    default_creds = scan.get("default_credentials", {}).get("default_credentials_present", False)
    rtsp_anonymous = scan.get("rtsp", {}).get("snapshot_leak", False)
    onvif_strength = {"none": 0, "basic": 5, "digest": 8}.get(scan.get("onvif", {}).get("auth_strength"), 4)
    firmware_age = scan.get("firmware", {}).get("firmware_age_days", 0)
    cve_count = len(scan.get("cve_map", {}).get("cves", []))
    exposure = 2 if scan.get("default_credentials", {}).get("default_credentials_present") else 1

    return {
        "default_credentials": default_creds,
        "open_ports_count": len(open_ports),
        "rtsp_anonymous": rtsp_anonymous,
        "onvif_strength": onvif_strength,
        "firmware_age": firmware_age,
        "known_cve_count": cve_count,
        "weak_protocols": weak_protocols,
        "attack_surface_score": len(open_ports) * 2 + (5 if default_creds else 0) + (3 if rtsp_anonymous else 0),
        "global_exposure": exposure,
    }



