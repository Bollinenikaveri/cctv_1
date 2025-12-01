"""CVE lookup helpers."""

from random import choice

from models.cve import CVEMapping

CVE_DATA = [
    {
        "cve_id": "CVE-2024-12345",
        "description": "Buffer overflow in RTSP parser",
        "cvss_score": 8.8,
        "severity": "High",
        "exploitability": "Proof of concept public",
        "patch": "Upgrade to firmware 5.6.2",
    },
    {
        "cve_id": "CVE-2023-44212",
        "description": "Default credential bypass",
        "cvss_score": 9.1,
        "severity": "Critical",
        "exploitability": "Easy",
        "patch": "Rotate credentials & disable legacy auth",
    },
    {
        "cve_id": "CVE-2022-77701",
        "description": "ONVIF profile escalation",
        "cvss_score": 7.6,
        "severity": "High",
        "exploitability": "Authenticated",
        "patch": "Restrict ONVIF services",
    },
]


async def map_cves(model: str, firmware_version: str) -> CVEMapping:
    sampled = CVE_DATA[:2] if "5.5" in firmware_version else CVE_DATA[1:]
    return CVEMapping(device_model=model, firmware_version=firmware_version, cves=sampled)



