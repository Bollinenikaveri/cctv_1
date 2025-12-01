"""Scan & port models."""

from typing import Optional
from pydantic import BaseModel


class PortInfo(BaseModel):
    port: int
    service: Optional[str]
    protocol: Optional[str]
    state: Optional[str]
    latency: Optional[float]


class PortScan(BaseModel):
    device_id: str
    ports: list[PortInfo]
    os_fingerprint: Optional[str]
    firmware_signature: Optional[str]



