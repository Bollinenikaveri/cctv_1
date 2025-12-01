"""Device data models."""

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field, IPvAnyAddress


class GeoInfo(BaseModel):
    country: Optional[str]
    city: Optional[str]
    isp: Optional[str]
    lat: Optional[float]
    lon: Optional[float]
    external: bool = False


class Device(BaseModel):
    id: Optional[str] = Field(alias="_id", default=None)
    ip: IPvAnyAddress
    port: int = 80
    vendor: Optional[str]
    model: Optional[str]
    firmware_version: Optional[str]
    status: Literal["online", "offline", "vulnerable", "secure"] = "offline"
    last_seen: Optional[datetime]
    geo: Optional[GeoInfo]


class DeviceCreate(BaseModel):
    ip: IPvAnyAddress
    port: int = 80
    vendor: Optional[str]
    model: Optional[str]
    firmware_version: Optional[str]



