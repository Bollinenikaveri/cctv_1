"""MongoDB Device Document using Beanie."""

from datetime import datetime
from typing import Literal, Optional

from beanie import Document
from pydantic import Field, IPvAnyAddress


class GeoInfo(Document):
    country: Optional[str]
    city: Optional[str]
    isp: Optional[str]
    lat: Optional[float]
    lon: Optional[float]
    external: bool = False


class DeviceDocument(Document):
    ip: IPvAnyAddress
    port: int = 80
    vendor: Optional[str]
    model: Optional[str]
    firmware_version: Optional[str]
    status: Literal["online", "offline", "vulnerable", "secure"] = "offline"
    last_seen: Optional[datetime]
    geo: Optional[GeoInfo]

    class Settings:
        name = "devices"
