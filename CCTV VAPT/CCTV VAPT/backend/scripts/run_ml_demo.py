"""Utility to exercise ML pipeline."""

import asyncio
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from modules import ml_engine  # noqa: E402

sample_scan = {
    "ip": "192.168.1.45",
    "port_scan": {
        "ports": [
            {"port": 23, "service": "telnet", "state": "open"},
            {"port": 80, "service": "http", "state": "open"},
            {"port": 554, "service": "rtsp", "state": "open"},
        ]
    },
    "default_credentials": {"default_credentials_present": True},
    "rtsp": {"snapshot_leak": True},
    "onvif": {"auth_strength": "none"},
    "firmware": {"firmware_age_days": 720},
    "cve_map": {"cves": [{"cve_id": "CVE-2024-12345"}]},
}


async def main():
    result = await ml_engine.full_pipeline_from_scan(sample_scan)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    asyncio.run(main())

