"""Scheduled Scan MongoDB model."""

from datetime import datetime
from typing import Optional, List
from beanie import Document
from pydantic import Field


class ScheduledScanDocument(Document):
    """Scheduled scan configuration stored in MongoDB."""
    
    schedule_id: str = Field(..., description="Unique schedule identifier")
    name: str = Field(..., description="Human-readable schedule name")
    description: Optional[str] = Field(None, description="Schedule description")
    
    # Schedule configuration
    cron_expression: str = Field(..., description="CRON expression for scheduling")
    frequency: str = Field(..., description="Human-readable frequency (daily/weekly/custom)")
    next_run_time: datetime = Field(..., description="Next scheduled execution time")
    last_run_time: Optional[datetime] = Field(None, description="Last execution time")
    
    # Scan parameters
    scan_parameters: dict = Field(default_factory=dict, description="Scan configuration")
    target_ip_ranges: List[str] = Field(default_factory=list, description="Target IP ranges")
    camera_models: List[str] = Field(default_factory=list, description="Camera model filters")
    ports: List[int] = Field(default_factory=list, description="Ports to scan")
    protocols: List[str] = Field(default_factory=list, description="Protocols to test")
    
    # Metadata
    created_by: str = Field(..., description="User who created the schedule")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = Field(default=True, description="Whether schedule is active")
    
    # Statistics
    total_runs: int = Field(default=0, description="Total number of executions")
    successful_runs: int = Field(default=0, description="Successful executions")
    failed_runs: int = Field(default=0, description="Failed executions")
    
    class Settings:
        name = "scheduled_scans"
        indexes = [
            "schedule_id",
            "created_by",
            "is_active",
            "next_run_time",
        ]
