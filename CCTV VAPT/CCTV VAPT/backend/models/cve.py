"""Firmware & CVE mapping models."""

from pydantic import BaseModel


class CVEEntry(BaseModel):
    cve_id: str
    description: str
    cvss_score: float
    severity: str
    exploitability: str
    patch: str


class CVEMapping(BaseModel):
    device_model: str
    firmware_version: str
    cves: list[CVEEntry]



