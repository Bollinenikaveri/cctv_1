"""Extended scan runner with scheduled scan support and real-time status updates."""

import logging
from datetime import datetime, timezone
from typing import Optional, List
import uuid

from models.scan_status import ScanStatusDocument, ScanStatusEnum
from models.scheduled_scan import ScheduledScanDocument
from modules.scanner_service import execute_full_scan
from modules.discovery import scan_ip_range
from core.db import get_database

logger = logging.getLogger(__name__)

# WebSocket connections for real-time updates
active_websocket_connections = {}


def register_websocket(scan_id: str, websocket):
    """Register a WebSocket connection for scan updates."""
    active_websocket_connections[scan_id] = websocket


def unregister_websocket(scan_id: str):
    """Unregister a WebSocket connection."""
    if scan_id in active_websocket_connections:
        del active_websocket_connections[scan_id]


async def broadcast_scan_event(scan_id: str, event_type: str, message: str, data: dict = None):
    """Broadcast a scan event to connected WebSocket clients."""
    if scan_id in active_websocket_connections:
        websocket = active_websocket_connections[scan_id]
        try:
            import json
            event = {
                "event_type": event_type,
                "timestamp": datetime.utcnow().isoformat(),
                "message": message,
                "data": data or {}
            }
            await websocket.send_text(json.dumps(event))
        except Exception as e:
            logger.error(f"Failed to broadcast event to WebSocket: {e}")


async def create_scan_status(
    device_id: Optional[str] = None,
    triggered_by: str = "system",
    scan_type: str = "manual",
    total_devices: int = 1
) -> ScanStatusDocument:
    """Create a new scan status document."""
    scan_id = f"scan_{uuid.uuid4().hex[:12]}"
    
    status = ScanStatusDocument(
        scan_id=scan_id,
        device_id=device_id,
        status=ScanStatusEnum.QUEUED,
        triggered_by=triggered_by,
        scan_type=scan_type,
        total_devices=total_devices,
    )
    
    await status.insert()
    return status


async def update_scan_progress(
    scan_id: str,
    status: Optional[ScanStatusEnum] = None,
    progress: Optional[int] = None,
    current_task: Optional[str] = None,
    devices_scanned: Optional[int] = None,
    vulnerabilities_found: Optional[int] = None,
    critical_findings: Optional[int] = None,
    event_type: Optional[str] = None,
    event_message: Optional[str] = None,
    event_data: Optional[dict] = None,
):
    """Update scan progress and broadcast to WebSocket clients."""
    scan_status = await ScanStatusDocument.find_one(
        ScanStatusDocument.scan_id == scan_id
    )
    
    if not scan_status:
        logger.error(f"Scan status not found: {scan_id}")
        return
    
    # Update fields
    if status:
        scan_status.status = status
        if status == ScanStatusEnum.RUNNING and not scan_status.started_at:
            scan_status.started_at = datetime.utcnow()
        elif status in [ScanStatusEnum.COMPLETED, ScanStatusEnum.FAILED, ScanStatusEnum.CANCELLED]:
            scan_status.completed_at = datetime.utcnow()
    
    if progress is not None:
        scan_status.progress_percentage = progress
    if current_task:
        scan_status.current_task = current_task
    if devices_scanned is not None:
        scan_status.devices_scanned = devices_scanned
    if vulnerabilities_found is not None:
        scan_status.vulnerabilities_found = vulnerabilities_found
    if critical_findings is not None:
        scan_status.critical_findings = critical_findings
    
    # Add event if provided
    if event_type and event_message:
        scan_status.add_event(event_type, event_message, event_data)
        
        # Broadcast to WebSocket
        await broadcast_scan_event(scan_id, event_type, event_message, event_data)
    
    await scan_status.save()


async def run_scheduled_scan(schedule: ScheduledScanDocument) -> dict:
    """Execute a scheduled scan based on schedule configuration."""
    logger.info(f"Running scheduled scan: {schedule.name}")
    
    # Create scan status
    scan_status = await create_scan_status(
        triggered_by=schedule.created_by,
        scan_type="scheduled",
        total_devices=0,  # Will be updated after discovery
    )
    
    scan_id = scan_status.scan_id
    
    try:
        # Update status to running
        await update_scan_progress(
            scan_id,
            status=ScanStatusEnum.RUNNING,
            progress=5,
            current_task="Discovering devices",
            event_type="scan_started",
            event_message=f"Scheduled scan '{schedule.name}' started",
            event_data={"schedule_id": schedule.schedule_id}
        )
        
        # Discover devices based on target IP ranges
        all_devices = []
        for ip_range in schedule.target_ip_ranges:
            # Parse IP range (e.g., "192.168.1.1-192.168.1.254")
            if "-" in ip_range:
                start_ip, end_ip = ip_range.split("-")
            else:
                start_ip = end_ip = ip_range
            
            devices = await scan_ip_range(
                start_ip.strip(),
                end_ip.strip(),
                schedule.ports,
                schedule.protocols
            )
            
            # Filter by camera models if specified
            if schedule.camera_models:
                devices = [
                    d for d in devices
                    if any(model.lower() in d.get("model", "").lower() for model in schedule.camera_models)
                ]
            
            all_devices.extend(devices)
        
        # Update total devices
        total_devices = len(all_devices)
        await update_scan_progress(
            scan_id,
            progress=15,
            current_task=f"Scanning {total_devices} devices",
            event_type="device_discovered",
            event_message=f"Discovered {total_devices} devices",
            event_data={"total_devices": total_devices}
        )
        
        # Update scan status with total devices
        scan_status_doc = await ScanStatusDocument.find_one(
            ScanStatusDocument.scan_id == scan_id
        )
        scan_status_doc.total_devices = total_devices
        await scan_status_doc.save()
        
        # Scan each device
        results = []
        for idx, device in enumerate(all_devices):
            try:
                # Calculate progress (15% to 90%)
                progress = 15 + int((idx / max(total_devices, 1)) * 75)
                
                await update_scan_progress(
                    scan_id,
                    progress=progress,
                    current_task=f"Scanning device {device['ip']}",
                    devices_scanned=idx + 1,
                )
                
                # Execute full scan
                result = await execute_full_scan(device)
                results.append(result)
                
                # Count vulnerabilities
                vuln_count = len(result.get("vulnerabilities", []))
                critical_count = len([
                    v for v in result.get("vulnerabilities", [])
                    if v.get("severity") == "Critical"
                ])
                
                if vuln_count > 0:
                    await update_scan_progress(
                        scan_id,
                        vulnerabilities_found=scan_status_doc.vulnerabilities_found + vuln_count,
                        critical_findings=scan_status_doc.critical_findings + critical_count,
                        event_type="vulnerability_found",
                        event_message=f"Found {vuln_count} vulnerabilities on {device['ip']}",
                        event_data={
                            "ip": device['ip'],
                            "vuln_count": vuln_count,
                            "critical_count": critical_count
                        }
                    )
                
                # Store scan result in database
                db = await get_database()
                await db.scan_results.insert_one(result)
                
            except Exception as e:
                logger.error(f"Failed to scan device {device.get('ip')}: {e}")
                continue
        
        # Mark as completed
        await update_scan_progress(
            scan_id,
            status=ScanStatusEnum.COMPLETED,
            progress=100,
            current_task="Scan completed",
            event_type="scan_completed",
            event_message=f"Scheduled scan completed. Scanned {total_devices} devices, found {scan_status_doc.vulnerabilities_found} vulnerabilities",
            event_data={
                "total_devices": total_devices,
                "vulnerabilities_found": scan_status_doc.vulnerabilities_found,
                "critical_findings": scan_status_doc.critical_findings
            }
        )
        
        return {
            "scan_id": scan_id,
            "status": "completed",
            "devices_scanned": total_devices,
            "vulnerabilities_found": scan_status_doc.vulnerabilities_found,
            "results": results
        }
        
    except Exception as e:
        logger.error(f"Scheduled scan failed: {e}")
        
        # Mark as failed
        await update_scan_progress(
            scan_id,
            status=ScanStatusEnum.FAILED,
            event_type="scan_failed",
            event_message=f"Scan failed: {str(e)}",
            event_data={"error": str(e)}
        )
        
        # Update scan status with error
        scan_status_doc = await ScanStatusDocument.find_one(
            ScanStatusDocument.scan_id == scan_id
        )
        scan_status_doc.error_message = str(e)
        await scan_status_doc.save()
        
        raise


async def run_manual_scan_with_status(device_id: str, triggered_by: str = "user") -> dict:
    """Run a manual scan on a single device with real-time status updates."""
    from bson import ObjectId
    
    # Get device
    db = await get_database()
    device = await db.devices.find_one({"_id": ObjectId(device_id)})
    
    if not device:
        raise ValueError(f"Device not found: {device_id}")
    
    # Create scan status
    scan_status = await create_scan_status(
        device_id=device_id,
        triggered_by=triggered_by,
        scan_type="manual",
        total_devices=1
    )
    
    scan_id = scan_status.scan_id
    
    try:
        # Start scan
        await update_scan_progress(
            scan_id,
            status=ScanStatusEnum.RUNNING,
            progress=10,
            current_task=f"Scanning device {device['ip']}",
            event_type="scan_started",
            event_message=f"Manual scan started for {device['ip']}",
            event_data={"device_id": device_id, "ip": device['ip']}
        )
        
        # Execute scan
        result = await execute_full_scan(device)
        
        # Update progress
        vuln_count = len(result.get("vulnerabilities", []))
        critical_count = len([
            v for v in result.get("vulnerabilities", [])
            if v.get("severity") == "Critical"
        ])
        
        await update_scan_progress(
            scan_id,
            progress=80,
            devices_scanned=1,
            vulnerabilities_found=vuln_count,
            critical_findings=critical_count,
            event_type="vulnerability_found",
            event_message=f"Found {vuln_count} vulnerabilities",
            event_data={"vuln_count": vuln_count, "critical_count": critical_count}
        )
        
        # Store result
        await db.scan_results.insert_one(result)
        
        # Complete
        await update_scan_progress(
            scan_id,
            status=ScanStatusEnum.COMPLETED,
            progress=100,
            current_task="Scan completed",
            event_type="scan_completed",
            event_message="Scan completed successfully",
            event_data={"vulnerabilities_found": vuln_count}
        )
        
        return {
            "scan_id": scan_id,
            "status": "completed",
            "result": result
        }
        
    except Exception as e:
        logger.error(f"Manual scan failed: {e}")
        
        await update_scan_progress(
            scan_id,
            status=ScanStatusEnum.FAILED,
            event_type="scan_failed",
            event_message=f"Scan failed: {str(e)}",
            event_data={"error": str(e)}
        )
        
        raise
