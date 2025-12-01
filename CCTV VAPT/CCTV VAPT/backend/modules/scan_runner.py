"""Scanner runner surface for API."""

from bson import ObjectId
from datetime import datetime, timezone
from random import random
from typing import List

from scanners import (
    nmap_scanner,
    rtsp_scanner,
    onvif_scanner,
    firmware_analyzer,
    cve_mapper,
    exploitation_path_generator,
)
import database.collections as collections
from . import scanner_service

TEST_CASES = [
    {
        "test_id": "TC-RTSP-001",
        "name": "RTSP Default Credentials",
        "owasp_mapping": "A1: Weak Auth",
        "cctv_top10": "CCTV-02",
        "severity": "Critical",
    },
    {
        "test_id": "TC-HTTP-004",
        "name": "Admin Panel Exposure",
        "owasp_mapping": "A5: Sensitive Data",
        "cctv_top10": "CCTV-05",
        "severity": "High",
    },
    {
        "test_id": "TC-ONVIF-010",
        "name": "ONVIF Misconfig",
        "owasp_mapping": "A4: Misconfig",
        "cctv_top10": "CCTV-07",
        "severity": "Medium",
    },
]


async def run_default_credentials(ip: str, port: int = 554) -> dict:
    return await rtsp_scanner.check_default_credentials(ip, port)


async def run_port_scan(ip: str, ports: List[int]) -> dict:
    return await nmap_scanner.run_port_scan(ip, ports)


async def run_rtsp(ip: str, credentials: tuple[str, str] | None = None) -> dict:
    return await rtsp_scanner.test_rtsp_stream(ip, credentials)


async def run_onvif(ip: str, port: int = 80) -> dict:
    return await onvif_scanner.probe_onvif(ip, port)


async def run_firmware(vendor: str, model: str, version: str) -> dict:
    return await firmware_analyzer.analyze_firmware(vendor, model, version)


async def run_cve_map(model: str, version: str) -> dict:
    mapping = await cve_mapper.map_cves(model, version)
    return mapping.dict()


async def run_configuration(ip: str) -> dict:
    return {
        "ip": ip,
        "insecure_services": ["telnet", "rtsp"],
        "weak_protocols": ["RTSP", "HTTP"],
        "recommendations": [
            "Disable telnet and enable SSH",
            "Restrict RTSP to authenticated channels",
        ],
    }


async def run(device_id: str):
    device = await collections.devices.find_one({"_id": ObjectId(device_id)})
    if not device:
        raise ValueError("Device not found")

    result = await scanner_service.execute_full_scan(device)
    inserted = await collections.scan_results.insert_one(result)

    vulns = result["vulnerabilities"]
    if vulns:
        for vuln in vulns:
            vuln["device_id"] = device_id
            vuln["scan_id"] = str(inserted.inserted_id)
            vuln["timestamp"] = datetime.now(timezone.utc).isoformat()
        await collections.vulnerabilities.insert_many(vulns)

    return result


async def run_scheduled_scan(schedule_id: str):
    """Run a scheduled scan."""
    # This is a placeholder for the actual scheduled scan logic
    # You might want to look up the schedule, find the target devices, and run scans on them
    print(f"Running scheduled scan for schedule: {schedule_id}")
    # For now, we can just return True or some status
    return {"status": "completed", "schedule_id": schedule_id}
