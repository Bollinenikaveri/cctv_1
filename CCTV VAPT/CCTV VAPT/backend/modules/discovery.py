"""Placeholder discovery service."""

from datetime import datetime, timezone
from ipaddress import ip_address
from random import randint, choice
from typing import Iterable, List

VENDORS = ["Hikvision", "Dahua", "Axis", "CP Plus", "Bosch", "Hanwha"]
MODELS = ["DS-2CD2143", "NVR4108", "Q6000-E", "CP-UNC-VA2", "XRN-1620", "VG5-613"]
STATUSES = ["online", "offline", "vulnerable", "secure"]
ISPS = ["ISP-One", "ISP-Two", "ISP-Global", "FiberLink"]
COUNTRIES = [
    ("IN", "New Delhi", 28.61, 77.2),
    ("US", "New York", 40.71, -74.0),
    ("SG", "Singapore", 1.35, 103.8),
    ("AE", "Dubai", 25.2, 55.27),
]


def _build_device(ip: str, port: int | None = None) -> dict:
    country, city, lat, lon = choice(COUNTRIES)
    return {
        "ip": ip,
        "port": port or choice([80, 554, 8000, 8080]),
        "vendor": choice(VENDORS),
        "model": choice(MODELS),
        "firmware_version": f"V{randint(3, 7)}.{randint(0, 9)}.{randint(10, 99)}",
        "status": choice(STATUSES),
        "last_seen": datetime.now(timezone.utc),
        "geo": {
            "country": country,
            "city": city,
            "isp": choice(ISPS),
            "external": choice([True, False]),
            "lat": lat,
            "lon": lon,
        },
        "open_ports": choice(
            [
                [80, 443, 554],
                [23, 80, 8000],
                [554, 8554],
                [22, 80, 443, 8899],
            ]
        ),
        "protocols": ["HTTP", "RTSP", "ONVIF", "SSH"],
    }


async def mock_discover_devices():
    """Return mocked discovery data for demo purposes."""
    return [_build_device(f"192.168.1.{randint(2, 250)}") for _ in range(3)]


async def scan_ip_range(start_ip: str, end_ip: str, ports: Iterable[int], protocols: Iterable[str]) -> List[dict]:
    """Simulated IP-range scanner."""
    start = int(ip_address(start_ip))
    end = int(ip_address(end_ip))
    sampled = []
    for addr in range(start, min(end, start + 20)):
        ip = str(ip_address(addr))
        device = _build_device(ip, port=choice(list(ports)))
        device["protocols"] = list(protocols)
        sampled.append(device)
    return sampled


async def discover_by_model(vendor: str, model: str, limit: int = 20) -> List[dict]:
    """Simulate vendor/model lookups."""
    devices = []
    for _ in range(limit):
        device = _build_device(f"10.{randint(0, 255)}.{randint(0, 255)}.{randint(0, 255)}")
        device["vendor"] = vendor or device["vendor"]
        device["model"] = model or device["model"]
        devices.append(device)
    return devices


async def discover_global_shodan(query: str, limit: int = 10) -> List[dict]:
    """Simulate an external Shodan-style aggregation."""
    matches = []
    for _ in range(limit):
        device = _build_device(f"{randint(20, 223)}.{randint(0,255)}.{randint(0,255)}.{randint(1,254)}")
        device["search_query"] = query
        device["external_source"] = "global-shodan-sim"
        device["exposure_level"] = choice(["low", "medium", "high"])
        matches.append(device)
    return matches

