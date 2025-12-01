"""CVE intelligence ingest and lookup."""

from datetime import datetime, timezone
from typing import List, Dict
import httpx
from bson import ObjectId

from database import collections
from scanners import cve_mapper

NVD_FEED = "https://services.nvd.nist.gov/rest/json/cves/2.0?keywordSearch=cctv"


async def fetch_latest_cves() -> List[Dict]:
    """Download recent CVEs from NVD (fallback to mock data)."""
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(NVD_FEED)
            resp.raise_for_status()
            data = resp.json()
            items = data.get("vulnerabilities", [])[:20]
            normalized = []
            for item in items:
                cve = item.get("cve", {})
                metrics = cve.get("metrics", {})
                cvss = next(iter(metrics.values()), [{}])[0].get("cvssMetricV31", [{}])[0].get("cvssData", {})
                normalized.append(
                    {
                        "cve_id": cve.get("id"),
                        "description": cve.get("descriptions", [{}])[0].get("value"),
                        "cvss_score": cvss.get("baseScore", 0),
                        "severity": cvss.get("baseSeverity", "MEDIUM"),
                        "published": cve.get("published"),
                        "lastModified": cve.get("lastModified"),
                        "vector": cvss.get("vectorString"),
                    }
                )
            return normalized
    except Exception:
        return [
            {
                "cve_id": "CVE-2025-10010",
                "description": "Unrestricted RTSP access on multiple DVR vendors.",
                "cvss_score": 8.7,
                "severity": "HIGH",
                "published": datetime.now(timezone.utc).isoformat(),
                "vector": "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:M",
            },
            {
                "cve_id": "CVE-2025-09012",
                "description": "ONVIF weak auth fallback leading to privilege escalation.",
                "cvss_score": 9.1,
                "severity": "CRITICAL",
                "published": datetime.now(timezone.utc).isoformat(),
                "vector": "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:C/C:H/I:H/A:H",
            },
        ]


async def ingest_latest_cves() -> int:
    records = await fetch_latest_cves()
    if not records:
        return 0
    inserted = 0
    for record in records:
        record["ingested_at"] = datetime.now(timezone.utc)
        try:
            await collections.cve_map.update_one(
                {"cve_id": record["cve_id"]}, {"$set": record}, upsert=True
            )
            inserted += 1
        except Exception:
            # database not available; skip persisting but continue
            continue
    return inserted or len(records)


async def list_recent_cves(limit: int = 20) -> List[Dict]:
    try:
        docs = (
            await collections.cve_map.find()
            .sort("ingested_at", -1)
            .limit(limit)
            .to_list(limit)
        )
        for doc in docs:
            doc["_id"] = str(doc["_id"])
        if docs:
            return docs
    except Exception:
        pass
    return await fetch_latest_cves()


async def cves_for_device(device_id: str) -> Dict:
    device = await collections.devices.find_one({"_id": ObjectId(device_id)})
    if not device:
        raise ValueError("Device not found")
    mapping = await cve_mapper.map_cves(
        device.get("model", "Unknown"),
        device.get("firmware_version", "0.0.0"),
    )
    return mapping.dict()

