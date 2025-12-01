"""Notification settings API routes."""

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

from utils.email_utils import send_test_email
from models.user_mongo import UserDocument

router = APIRouter(prefix="/settings", tags=["Settings"])


class NotificationSettings(BaseModel):
    """Notification settings model."""
    notification_email: EmailStr
    scan_frequency: str = "daily"
    enabled: bool = True
    # Notification type preferences
    send_login_alerts: bool = True
    send_vulnerability_alerts: bool = True
    send_scan_reports: bool = True


class TestEmailRequest(BaseModel):
    """Test email request model."""
    email: EmailStr


# In-memory storage for now (you can move this to MongoDB later)
_notification_settings = {
    "notification_email": "soc@sih-team.gov",
    "scan_frequency": "daily",
    "enabled": True,
    "send_login_alerts": True,
    "send_vulnerability_alerts": True,
    "send_scan_reports": True,
}


@router.get("/notifications", response_model=NotificationSettings)
async def get_notification_settings():
    """Get current notification settings."""
    return NotificationSettings(**_notification_settings)


@router.post("/notifications")
async def update_notification_settings(settings: NotificationSettings):
    """Update notification settings."""
    global _notification_settings
    _notification_settings = settings.dict()
    return {"message": "Settings updated successfully", "settings": settings}


@router.post("/test-email")
async def send_test_email_endpoint(request: TestEmailRequest):
    """Send a test email to verify email configuration."""
    try:
        await send_test_email(
            email=request.email,
            name="Test User"
        )
        return {
            "message": f"Test email sent successfully to {request.email}",
            "success": True
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to send test email: {str(e)}"
        )
