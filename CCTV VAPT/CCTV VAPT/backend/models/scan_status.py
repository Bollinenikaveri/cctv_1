"""Scan Status MongoDB model for real-time tracking."""

from datetime import datetime
from typing import Optional, List, Dict
from beanie import Document
from pydantic import Field
from enum import Enum


class ScanStatusEnum(str, Enum):
    """Scan status enumeration."""
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ScanProgressEvent(dict):
    """Individual scan progress event."""
    event_type: str  # scan_started, port_scanned, vulnerability_found, device_discovered, scan_completed
    timestamp: datetime
    message: str
    data: Optional[Dict] = None


class ScanStatusDocument(Document):
    """Real-time scan status tracking."""
    
    scan_id: str = Field(..., description="Unique scan identifier")
    device_id: Optional[str] = Field(None, description="Target device ID if single device scan")
    
    # Status tracking
    status: ScanStatusEnum = Field(default=ScanStatusEnum.QUEUED)
    progress_percentage: int = Field(default=0, ge=0, le=100)
    
    # Timestamps
    queued_at: datetime = Field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    # Progress metrics
    total_devices: int = Field(default=0, description="Total devices to scan")
    devices_scanned: int = Field(default=0, description="Devices scanned so far")
    vulnerabilities_found: int = Field(default=0, description="Total vulnerabilities found")
    critical_findings: int = Field(default=0, description="Critical vulnerabilities found")
    
    # Detailed progress
    current_task: Optional[str] = Field(None, description="Current scan task")
    eta_seconds: Optional[int] = Field(None, description="Estimated time to completion")
    
    # Events log (for real-time streaming)
    events: List[Dict] = Field(default_factory=list, description="Scan events log")
    
    # Error tracking
    error_message: Optional[str] = None
    error_details: Optional[Dict] = None
    
    # Metadata
    triggered_by: str = Field(..., description="User or schedule that triggered scan")
    scan_type: str = Field(default="manual", description="manual/scheduled/automated")
    
    class Settings:
        name = "scan_status"
        indexes = [
            "scan_id",
            "status",
            "queued_at",
            "device_id",
        ]
    
    def add_event(self, event_type: str, message: str, data: Optional[Dict] = None):
        """Add a progress event."""
        event = {
            "event_type": event_type,
            "timestamp": datetime.utcnow(),
            "message": message,
            "data": data or {}
        }
        self.events.append(event)
        return event
