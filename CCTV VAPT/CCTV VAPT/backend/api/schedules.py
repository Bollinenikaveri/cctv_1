"""Scheduled Scan API endpoints."""

from typing import List, Optional
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field

from models.scheduled_scan import ScheduledScanDocument
from modules import scheduler
from core.auth_middleware import get_current_user
from models.user_mongo import UserDocument
from utils.serializers import serialize_one, serialize_many

router = APIRouter(prefix="/schedules", tags=["Scheduled Scans"])


class CreateScheduleRequest(BaseModel):
    """Request to create a new scheduled scan."""
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    cron_expression: str = Field(..., description="CRON expression (e.g., '0 2 * * *' for daily at 2 AM)")
    frequency: str = Field(..., description="Human-readable frequency (daily/weekly/custom)")
    target_ip_ranges: List[str] = Field(..., description="Target IP ranges (e.g., ['192.168.1.1-192.168.1.254'])")
    camera_models: List[str] = Field(default_factory=list, description="Camera model filters (optional)")
    ports: List[int] = Field(default_factory=lambda: [22, 23, 80, 443, 554, 8000, 8080, 8899])
    protocols: List[str] = Field(default_factory=lambda: ["HTTP", "RTSP", "ONVIF", "SSH"])
    scan_parameters: dict = Field(default_factory=dict, description="Additional scan parameters")


class UpdateScheduleRequest(BaseModel):
    """Request to update a scheduled scan."""
    name: Optional[str] = None
    description: Optional[str] = None
    cron_expression: Optional[str] = None
    frequency: Optional[str] = None
    target_ip_ranges: Optional[List[str]] = None
    camera_models: Optional[List[str]] = None
    ports: Optional[List[int]] = None
    protocols: Optional[List[str]] = None
    scan_parameters: Optional[dict] = None
    is_active: Optional[bool] = None


@router.post("/", status_code=201)
async def create_schedule(
    request: CreateScheduleRequest,
    current_user: UserDocument = Depends(get_current_user)
):
    """Create a new scheduled scan.
    
    CRON Expression Examples:
    - Daily at 2 AM: '0 2 * * *'
    - Every 6 hours: '0 */6 * * *'
    - Weekly on Monday at 3 AM: '0 3 * * 1'
    - Every weekday at 1 AM: '0 1 * * 1-5'
    """
    try:
        schedule = await scheduler.create_schedule(
            name=request.name,
            cron_expression=request.cron_expression,
            frequency=request.frequency,
            created_by=current_user.email,
            scan_parameters=request.scan_parameters,
            target_ip_ranges=request.target_ip_ranges,
            camera_models=request.camera_models,
            ports=request.ports,
            protocols=request.protocols,
            description=request.description,
        )
        
        return {
            "success": True,
            "message": "Scheduled scan created successfully",
            "schedule": serialize_one(schedule.dict())
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to create schedule: {str(e)}")


@router.get("/")
async def list_schedules(
    current_user: UserDocument = Depends(get_current_user)
):
    """Get all scheduled scans for the current user."""
    try:
        # Admin can see all schedules, regular users see only their own
        if current_user.role == "admin":
            schedules = await scheduler.get_all_schedules()
        else:
            schedules = await scheduler.get_all_schedules(created_by=current_user.email)
        
        return {
            "success": True,
            "count": len(schedules),
            "schedules": serialize_many([s.dict() for s in schedules])
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch schedules: {str(e)}")


@router.get("/{schedule_id}")
async def get_schedule(
    schedule_id: str,
    current_user: UserDocument = Depends(get_current_user)
):
    """Get a specific scheduled scan by ID."""
    try:
        schedule = await scheduler.get_schedule(schedule_id)
        
        if not schedule:
            raise HTTPException(status_code=404, detail="Schedule not found")
        
        # Check permissions
        if current_user.role != "admin" and schedule.created_by != current_user.email:
            raise HTTPException(status_code=403, detail="Not authorized to view this schedule")
        
        return {
            "success": True,
            "schedule": serialize_one(schedule.dict())
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch schedule: {str(e)}")


@router.put("/{schedule_id}")
async def update_schedule(
    schedule_id: str,
    request: UpdateScheduleRequest,
    current_user: UserDocument = Depends(get_current_user)
):
    """Update a scheduled scan."""
    try:
        # Get existing schedule
        existing = await scheduler.get_schedule(schedule_id)
        
        if not existing:
            raise HTTPException(status_code=404, detail="Schedule not found")
        
        # Check permissions
        if current_user.role != "admin" and existing.created_by != current_user.email:
            raise HTTPException(status_code=403, detail="Not authorized to update this schedule")
        
        # Update schedule
        updates = request.dict(exclude_unset=True)
        updated_schedule = await scheduler.update_schedule(schedule_id, updates)
        
        return {
            "success": True,
            "message": "Schedule updated successfully",
            "schedule": serialize_one(updated_schedule.dict())
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to update schedule: {str(e)}")


@router.delete("/{schedule_id}")
async def delete_schedule(
    schedule_id: str,
    current_user: UserDocument = Depends(get_current_user)
):
    """Delete a scheduled scan."""
    try:
        # Get existing schedule
        existing = await scheduler.get_schedule(schedule_id)
        
        if not existing:
            raise HTTPException(status_code=404, detail="Schedule not found")
        
        # Check permissions
        if current_user.role != "admin" and existing.created_by != current_user.email:
            raise HTTPException(status_code=403, detail="Not authorized to delete this schedule")
        
        # Delete schedule
        success = await scheduler.delete_schedule(schedule_id)
        
        if not success:
            raise HTTPException(status_code=500, detail="Failed to delete schedule")
        
        return {
            "success": True,
            "message": "Schedule deleted successfully"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete schedule: {str(e)}")


@router.post("/{schedule_id}/toggle")
async def toggle_schedule(
    schedule_id: str,
    current_user: UserDocument = Depends(get_current_user)
):
    """Toggle a schedule's active status."""
    try:
        # Get existing schedule
        existing = await scheduler.get_schedule(schedule_id)
        
        if not existing:
            raise HTTPException(status_code=404, detail="Schedule not found")
        
        # Check permissions
        if current_user.role != "admin" and existing.created_by != current_user.email:
            raise HTTPException(status_code=403, detail="Not authorized to modify this schedule")
        
        # Toggle active status
        new_status = not existing.is_active
        updated_schedule = await scheduler.update_schedule(
            schedule_id,
            {"is_active": new_status}
        )
        
        return {
            "success": True,
            "message": f"Schedule {'activated' if new_status else 'deactivated'} successfully",
            "schedule": serialize_one(updated_schedule.dict())
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to toggle schedule: {str(e)}")
