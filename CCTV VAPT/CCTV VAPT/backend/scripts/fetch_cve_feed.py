"""CLI to ingest latest CVE feed."""

import asyncio
import os
import sys

ROOT = os.path.dirname(os.path.dirname(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from modules import cve_service  # noqa: E402


async def main():
    ingested = await cve_service.ingest_latest_cves()
    print(f"Ingested {ingested} CVE records")


if __name__ == "__main__":
    asyncio.run(main())



