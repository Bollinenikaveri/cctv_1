"""Populate Mongo with sample CCTV data."""

import asyncio
import os
import sys
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from database import collections  # noqa: E402


SAMPLE_DEVICES = [
    {
        "ip": "192.168.10.45",
        "port": 554,
        "vendor": "Hikvision",
        "model": "DS-2CD2143",
        "firmware_version": "V5.5.82",
        "status": "vulnerable",
        "open_ports": [23, 80, 554, 8000],
        "geo": {"city": "New Delhi", "country": "IN", "lat": 28.6, "lon": 77.2, "external": True},
        "last_seen": datetime.now(timezone.utc),
    },
    {
        "ip": "10.0.40.20",
        "port": 80,
        "vendor": "Axis",
        "model": "Q6000-E",
        "firmware_version": "9.80.3",
        "status": "online",
        "open_ports": [22, 80, 443],
        "geo": {"city": "Mumbai", "country": "IN", "lat": 19.07, "lon": 72.87, "external": False},
        "last_seen": datetime.now(timezone.utc),
    },
]


async def main():
    await collections.devices.delete_many({})
    await collections.devices.insert_many(SAMPLE_DEVICES)
    print(f"Seeded {len(SAMPLE_DEVICES)} devices.")


if __name__ == "__main__":
    asyncio.run(main())



