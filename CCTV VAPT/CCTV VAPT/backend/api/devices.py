"""Device discovery & listing API."""

from fastapi import APIRouter, HTTPException
from bson import ObjectId

from core.db import database
from models.device import Device, DeviceCreate
from modules.discovery import mock_discover_devices
from utils.serializers import serialize_doc, serialize_many
import logging

router = APIRouter(prefix="/devices", tags=["devices"])


@router.get("/")
async def list_devices(limit: int = 200):
    try:
        cursor = database.devices.find().sort("last_seen", -1).limit(limit)
        items = await cursor.to_list(limit)
        return {"items": serialize_many(items)}
    except Exception:  # pragma: no cover - fallback when DB is unavailable
        # If database is not available, return mocked discovery items so UI can function
        logging.exception("Database unavailable when listing devices; returning mock data")
        devices = await mock_discover_devices()
        return {"items": serialize_many(devices)}


@router.post("/", response_model=Device)
async def create_device(payload: DeviceCreate):
    device = payload.dict()
    device["status"] = "offline"
    result = await database.devices.insert_one(device)
    saved = await database.devices.find_one({"_id": result.inserted_id})
    return Device(**serialize_doc(saved))


@router.post("/discover")
async def discover_devices():
    devices = await mock_discover_devices()
    inserted = 0
    try:
        if devices:
            # attempt to insert; if DB not available this will raise
            await database.devices.insert_many(devices)
            inserted = len(devices)
    except Exception as exc:  # pragma: no cover - runtime environment dependent
        logging.exception("Failed to insert discovered devices into DB")
        return {"discovered": len(devices), "inserted": inserted, "db_error": str(exc)}
    return {"discovered": len(devices), "inserted": inserted}


@router.get("/{device_id}", response_model=Device)
async def get_device(device_id: str):
    doc = await database.devices.find_one({"_id": ObjectId(device_id)})
    if not doc:
        raise HTTPException(status_code=404, detail="Device not found")
    return Device(**serialize_doc(doc))

