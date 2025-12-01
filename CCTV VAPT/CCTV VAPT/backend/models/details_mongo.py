from typing import Optional
from beanie import Document
from pydantic import Field

class DetailsDocument(Document):
    ip_address: str
    port: int
    protocol: Optional[str] = None
    asn: Optional[str] = None
    isp: Optional[str] = None
    organization: Optional[str] = None
    country: Optional[str] = None
    country_code: Optional[str] = None
    city: Optional[str] = None
    region: Optional[str] = None
    postal_code: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    product: Optional[str] = None
    version: Optional[str] = None
    os: Optional[str] = None
    vulnerabilities: Optional[str] = None
    vuln_count: int = 0
    tags: Optional[str] = None
    is_honeypot: Optional[str] = None
    last_update: Optional[str] = None
    scan_date: Optional[str] = None

    class Settings:
        name = "Details"
