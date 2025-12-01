"""Discovery engine endpoints."""

from typing import List, Optional

from fastapi import APIRouter
from pydantic import BaseModel, IPvAnyAddress

from modules import discovery


class IpRangeRequest(BaseModel):
    start_ip: IPvAnyAddress
    end_ip: IPvAnyAddress
    ports: List[int] = [80, 554, 8000, 8899]
    protocols: List[str] = ["HTTP", "RTSP", "ONVIF"]


class ModelDiscoveryRequest(BaseModel):
    vendor: Optional[str] = None
    model: Optional[str] = None
    limit: int = 25


class ShodanDiscoveryRequest(BaseModel):
    query: str
    limit: int = 20


router = APIRouter(prefix="/discover", tags=["discovery"])


@router.post("/ip-range")
async def discover_ip_range(payload: IpRangeRequest):
    devices = await discovery.scan_ip_range(
        str(payload.start_ip),
        str(payload.end_ip),
        payload.ports,
        payload.protocols,
    )
    return {"items": devices, "method": "ip-range"}


@router.post("/by-model")
async def discover_by_model(payload: ModelDiscoveryRequest):
    devices = await discovery.discover_by_model(payload.vendor or "", payload.model or "", payload.limit)
    return {"items": devices, "method": "model"}


@router.post("/global-shodan")
async def discover_global_shodan(payload: ShodanDiscoveryRequest):
    devices = await discovery.discover_global_shodan(payload.query, payload.limit)
    return {"items": devices, "method": "global-shodan"}



