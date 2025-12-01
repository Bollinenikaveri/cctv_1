"""MongoDB Scan Document using Beanie."""

from datetime import datetime
from typing import Optional

from beanie import Document
from pydantic import Field


class ScanDocument(Document):
    device_ip: str
    scan_type: str
    status: str = "pending"
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    results: Optional[dict]

    class Settings:
        name = "scans"
