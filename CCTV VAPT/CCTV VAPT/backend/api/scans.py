"""Scan result APIs."""

from typing import List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, IPvAnyAddress

from core.db import database
from modules import scan_runner
from utils.serializers import serialize_many

router = APIRouter(prefix="/scans", tags=["scans"])


class DefaultCredsRequest(BaseModel):
    ip: IPvAnyAddress
    port: int = 554


class PortScanRequest(BaseModel):
    ip: IPvAnyAddress
    ports: List[int] = [22, 23, 80, 443, 554, 8000, 8899]


class RtspScanRequest(BaseModel):
    ip: IPvAnyAddress
    username: Optional[str] = None
    password: Optional[str] = None


class OnvifScanRequest(BaseModel):
    ip: IPvAnyAddress
    port: int = 80


class FirmwareScanRequest(BaseModel):
    vendor: str
    model: str
    firmware_version: str


class CVEMapRequest(BaseModel):
    model: str
    firmware_version: str


class ConfigScanRequest(BaseModel):
    ip: IPvAnyAddress


@router.post("/default-creds")
async def scan_default_credentials(payload: DefaultCredsRequest):
    return await scan_runner.run_default_credentials(str(payload.ip), payload.port)


@router.post("/ports")
async def scan_ports(payload: PortScanRequest):
    return await scan_runner.run_port_scan(str(payload.ip), payload.ports)


@router.post("/rtsp")
async def scan_rtsp(payload: RtspScanRequest):
    creds = (payload.username, payload.password) if payload.username and payload.password else None
    return await scan_runner.run_rtsp(str(payload.ip), creds)


@router.post("/onvif")
async def scan_onvif(payload: OnvifScanRequest):
    return await scan_runner.run_onvif(str(payload.ip), payload.port)


@router.post("/firmware")
async def scan_firmware(payload: FirmwareScanRequest):
    return await scan_runner.run_firmware(payload.vendor, payload.model, payload.firmware_version)


@router.post("/cve-map")
async def scan_cve_map(payload: CVEMapRequest):
    return await scan_runner.run_cve_map(payload.model, payload.firmware_version)


@router.post("/configuration")
async def scan_configuration(payload: ConfigScanRequest):
    return await scan_runner.run_configuration(str(payload.ip))


@router.get("/{device_id}/vulnerabilities")
async def get_vulnerabilities(device_id: str):
    cursor = database.vulnerabilities.find({"device_id": device_id})
    items = await cursor.to_list(500)
    return {"items": serialize_many(items)}


@router.post("/{device_id}/run")
async def run_scan(device_id: str):
    try:
        return await scan_runner.run(device_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

