"""Scan Status API endpoints."""

from typing import List, Optional
from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel

from models.scan_status import ScanStatusDocument, ScanStatusEnum
from modules.scan_runner_extended import run_manual_scan_with_status
from core.auth_middleware import get_current_user
from models.user_mongo import UserDocument
from utils.serializers import serialize_one, serialize_many

router = APIRouter(prefix="/scan-status", tags=["Scan Status"])


@router.get("")
async def list_scan_statuses(
    status: Optional[ScanStatusEnum] = Query(None, description="Filter by status"),
    limit: int = Query(50, ge=1, le=200),
    current_user: UserDocument = Depends(get_current_user)
):
    """Get all scan statuses with optional filtering."""
    try:
        query = {}
        if status:
            query["status"] = status
        
        # Regular users see only their scans, admins see all
        if current_user.role != "admin":
            query["triggered_by"] = current_user.email
        
        statuses = await ScanStatusDocument.find(query).sort("-queued_at").limit(limit).to_list()
        
        return {
            "success": True,
            "count": len(statuses),
            "statuses": serialize_many([s.dict() for s in statuses])
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch scan statuses: {str(e)}")


@router.get("/{scan_id}")
async def get_scan_status(
    scan_id: str,
    current_user: UserDocument = Depends(get_current_user)
):
    """Get detailed status for a specific scan."""
    try:
        scan_status = await ScanStatusDocument.find_one(
            ScanStatusDocument.scan_id == scan_id
        )
        
        if not scan_status:
            raise HTTPException(status_code=404, detail="Scan not found")
        
        # Check permissions
        if current_user.role != "admin" and scan_status.triggered_by != current_user.email:
            raise HTTPException(status_code=403, detail="Not authorized to view this scan")
        
        return {
            "success": True,
            "status": serialize_one(scan_status.dict())
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch scan status: {str(e)}")


@router.get("/{scan_id}/events")
async def get_scan_events(
    scan_id: str,
    limit: int = Query(100, ge=1, le=500),
    current_user: UserDocument = Depends(get_current_user)
):
    """Get event log for a specific scan."""
    try:
        scan_status = await ScanStatusDocument.find_one(
            ScanStatusDocument.scan_id == scan_id
        )
        
        if not scan_status:
            raise HTTPException(status_code=404, detail="Scan not found")
        
        # Check permissions
        if current_user.role != "admin" and scan_status.triggered_by != current_user.email:
            raise HTTPException(status_code=403, detail="Not authorized to view this scan")
        
        # Get latest events
        events = scan_status.events[-limit:] if scan_status.events else []
        
        return {
            "success": True,
            "scan_id": scan_id,
            "event_count": len(events),
            "events": events
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch scan events: {str(e)}")


@router.post("/{device_id}/start")
async def start_device_scan(
    device_id: str,
    current_user: UserDocument = Depends(get_current_user)
):
    """Start a manual scan on a specific device with real-time status tracking."""
    try:
        result = await run_manual_scan_with_status(
            device_id=device_id,
            triggered_by=current_user.email
        )
        
        return {
            "success": True,
            "message": "Scan started successfully",
            "scan_id": result["scan_id"],
            "websocket_url": f"/api/v1/ws/scan-status/{result['scan_id']}"
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start scan: {str(e)}")


@router.get("/active/count")
async def get_active_scan_count(
    current_user: UserDocument = Depends(get_current_user)
):
    """Get count of currently active scans."""
    try:
        query = {"status": {"$in": [ScanStatusEnum.QUEUED, ScanStatusEnum.RUNNING]}}
        
        if current_user.role != "admin":
            query["triggered_by"] = current_user.email
        
        count = await ScanStatusDocument.find(query).count()
        
        return {
            "success": True,
            "active_scans": count
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to count active scans: {str(e)}")
