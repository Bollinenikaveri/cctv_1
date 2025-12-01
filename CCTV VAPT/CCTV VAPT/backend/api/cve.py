"""CVE intelligence endpoints."""

from fastapi import APIRouter, HTTPException

from modules import cve_service

router = APIRouter(prefix="/cve", tags=["cve"])


@router.get("/recent")
async def recent_cves(limit: int = 20):
    items = await cve_service.list_recent_cves(limit)
    return {"items": items}


@router.post("/ingest")
async def ingest_feed():
    ingested = await cve_service.ingest_latest_cves()
    if ingested == 0:
        raise HTTPException(status_code=500, detail="Unable to ingest CVE feed")
    return {"ingested": ingested}


@router.get("/device/{device_id}")
async def device_cves(device_id: str):
    try:
        return await cve_service.cves_for_device(device_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

