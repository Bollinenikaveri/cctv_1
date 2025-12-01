"""Real network scan API endpoint.

This module provides the API endpoint for real network CCTV scanning using
Nmap, ONVIF, and RTSP testing.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
import uuid
import logging
import ipaddress

from modules.real_network_scanner import get_real_network_scanner
from models.scan_status import ScanStatusDocument, ScanStatusEnum
from core.auth_middleware import get_current_user
from models.user_mongo import UserDocument
from fastapi import Depends
from utils.serializers import serialize_doc

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/scan", tags=["real_network_scan"])


class RealScanRequest(BaseModel):
    """Request model for real network scan."""
    target: str = Field(..., description="IP address or CIDR range (e.g., 192.168.1.100 or 192.168.1.0/24)")
    scan_type: str = Field("full", description="Scan type: full, quick, or deep")


class RealScanResponse(BaseModel):
    """Response model for real network scan."""
    scan_id: str
    timestamp: str
    status: str
    target: str
    summary: Dict[str, Any]
    devices: List[Dict[str, Any]]


@router.post("/real-network", response_model=RealScanResponse)
async def run_real_network_scan(
    request: RealScanRequest,
    current_user: UserDocument = Depends(get_current_user)
):
    """
    Run comprehensive real network CCTV scan.
    
    This endpoint performs:
    1. Host discovery using Nmap
    2. CCTV-specific port scanning (14 ports)
    3. ONVIF device enumeration
    4. RTSP stream testing
    5. CVE vulnerability mapping
    6. ML risk predictions
    7. Exposure metrics calculation
    
    Args:
        request: Scan configuration with IP/CIDR target
        current_user: Authenticated user (injected)
    
    Returns:
        Complete real scan results
    """
    # Validate IP/CIDR input
    try:
        if '/' in request.target:
            # CIDR notation
            ipaddress.ip_network(request.target, strict=False)
        else:
            # Single IP
            ipaddress.ip_address(request.target)
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid IP address or CIDR range: {str(e)}"
        )
    
    scan_id = str(uuid.uuid4())
    timestamp = datetime.utcnow().isoformat() + "Z"
    
    logger.info(f"Starting real network scan {scan_id} on {request.target}")
    
    # Store initial scan status
    scan_status = ScanStatusDocument(
        scan_id=scan_id,
        status=ScanStatusEnum.RUNNING,
        started_at=datetime.utcnow(),
        total_devices=0,
        triggered_by=current_user.email,
        scan_type="real_network",
        current_task=f"Scanning {request.target}"
    )
    
    try:
        await scan_status.insert()
    except Exception as e:
        logger.warning(f"Failed to create scan status: {e}")
    
    try:
        # Get real network scanner
        real_scanner = get_real_network_scanner()
        
        # Define WebSocket callback for status updates
        async def websocket_callback(update_data: Dict[str, Any]):
            """Update scan status in database."""
            try:
                scan_status.current_task = update_data.get('message')
                scan_status.progress_percentage = update_data.get('progress', 0)
                # We could also update events here if we want
                await scan_status.save()
            except Exception as e:
                logger.error(f"Failed to update scan status: {e}")
        
        # Run real scan
        scan_results = await real_scanner.run_real_scan(
            target=request.target,
            scan_id=scan_id,
            websocket_callback=websocket_callback
        )
        
        # Store complete results
        scan_results['scan_id'] = scan_id
        scan_results['mode'] = 'real_network'
        
        from core.db import get_database
        db = await get_database()
        
        try:
            await db.scan_results.insert_one(scan_results)
        except Exception as e:
            logger.error(f"Failed to store scan results: {e}")
        
        # Update final status
        try:
            scan_status.status = ScanStatusEnum.COMPLETED
            scan_status.completed_at = datetime.utcnow()
            scan_status.total_devices = len(scan_results.get('devices', []))
            scan_status.progress_percentage = 100
            scan_status.current_task = "Completed"
            await scan_status.save()
        except Exception as e:
            logger.error(f"Failed to update final status: {e}")
        
        
        # Build comprehensive summary for frontend Dashboard
        devices = scan_results.get('devices', [])
        vulnerabilities = scan_results.get('vulnerabilities', [])
        
        # Calculate vulnerable devices count
        vulnerable_devices = sum(1 for d in devices if d.get('vuln_count', 0) > 0)
        
        # Calculate critical findings
        critical_findings = sum(1 for v in vulnerabilities if v.get('severity', '').lower() == 'critical')
        
        # Calculate breach probability average
        ml_predictions = scan_results.get('ml_predictions', {})
        breach_probs = ml_predictions.get('breach_probability', [])
        breach_probability_avg = (
            sum(p.get('probability', 0) for p in breach_probs) / len(breach_probs) * 100
            if breach_probs else 0
        )
        
        # Aggregate port statistics
        port_counts = {}
        for device in devices:
            for port_info in device.get('ports', []):
                if port_info.get('state') == 'open':
                    port = port_info.get('port')
                    service = port_info.get('service', 'unknown')
                    key = f"{port}/{service}"
                    port_counts[key] = port_counts.get(key, 0) + 1
        
        open_ports_detail = [
            {"port": key, "count": count}
            for key, count in sorted(port_counts.items(), key=lambda x: x[1], reverse=True)
        ][:10]  # Top 10
        
        # Aggregate RTSP/ONVIF stats
        rtsp_accessible = sum(1 for d in devices if d.get('rtsp', {}).get('rtsp_accessible'))
        onvif_enabled = sum(1 for d in devices if d.get('onvif', {}).get('onvif_enabled'))
        
        # Firmware stats
        firmware_outdated = sum(1 for d in devices if d.get('risk_score', 0) >= 30)
        
        # Build summary
        summary = {
            "total_devices": len(devices),
            "vulnerable_devices": vulnerable_devices,
            "critical_findings": critical_findings,
            "breach_probability_avg": round(breach_probability_avg, 1),
            "discovered_hosts": len(scan_results.get('discovered_hosts', [])),
            "open_ports_detail": open_ports_detail,
            "rtsp": {
                "accessible": rtsp_accessible,
                "total": len(devices)
            },
            "onvif": {
                "enabled": onvif_enabled,
                "total": len(devices)
            },
            "firmware": {
                "outdated": firmware_outdated,
                "total": len(devices)
            },
            "cves": {
                "total": len(vulnerabilities),
                "critical": critical_findings,
                "high": sum(1 for v in vulnerabilities if v.get('severity', '').lower() == 'high'),
                "medium": sum(1 for v in vulnerabilities if v.get('severity', '').lower() == 'medium'),
            },
            "vulnerabilities": vulnerabilities[:20],  # Top 20 for table
            "exposure_metrics": scan_results.get('exposure_metrics', {}),
        }
        
        return RealScanResponse(
            scan_id=scan_id,
            timestamp=timestamp,
            status="completed",
            target=request.target,
            summary=summary,
            devices=scan_results.get('devices', [])
        )
        
    except Exception as e:
        logger.error(f"Real network scan failed: {e}", exc_info=True)
        
        # Update status to failed
        try:
            if 'scan_status' in locals():
                scan_status.status = ScanStatusEnum.FAILED
                scan_status.completed_at = datetime.utcnow()
                scan_status.error_message = str(e)
                await scan_status.save()
        except:
            pass
        
        raise HTTPException(status_code=500, detail=f"Real network scan failed: {str(e)}")


@router.post("/auto-network", response_model=RealScanResponse)
async def run_auto_network_scan(
    scan_type: str = "full",
    current_user: UserDocument = Depends(get_current_user)
):
    """
    Automatically detect network subnet and run scan.
    """
    import netifaces
    
    target_subnet = None
    
    try:
        # Try to find default gateway interface first
        gateways = netifaces.gateways()
        default_gateway = gateways.get('default', {}).get(netifaces.AF_INET)
        
        if default_gateway:
            interface = default_gateway[1]
            if_addrs = netifaces.ifaddresses(interface).get(netifaces.AF_INET)
            if if_addrs:
                addr_info = if_addrs[0]
                ip = addr_info['addr']
                netmask = addr_info['netmask']
                # Calculate CIDR
                network = ipaddress.IPv4Network(f"{ip}/{netmask}", strict=False)
                target_subnet = str(network)
                logger.info(f"Auto-detected network via default gateway: {target_subnet} (IP: {ip})")
        
        # Fallback: iterate all interfaces if no default gateway found or failed
        if not target_subnet:
             for interface in netifaces.interfaces():
                 if_addrs = netifaces.ifaddresses(interface).get(netifaces.AF_INET)
                 if if_addrs:
                     addr_info = if_addrs[0]
                     ip = addr_info['addr']
                     # Skip localhost
                     if not ip.startswith('127.'):
                         netmask = addr_info['netmask']
                         network = ipaddress.IPv4Network(f"{ip}/{netmask}", strict=False)
                         target_subnet = str(network)
                         logger.info(f"Auto-detected network via interface {interface}: {target_subnet} (IP: {ip})")
                         break
                         
        if not target_subnet:
            raise HTTPException(status_code=400, detail="Could not auto-detect network subnet. Please enter manually.")
            
        # Create request object and delegate to main scan function
        request = RealScanRequest(target=target_subnet, scan_type=scan_type)
        return await run_real_network_scan(request, current_user)
        
    except Exception as e:
        logger.error(f"Auto-scan failed: {e}")
        raise HTTPException(status_code=500, detail=f"Auto-scan failed: {str(e)}")


@router.get("/real-network/{scan_id}")
async def get_real_scan_result(scan_id: str):
    """
    Retrieve a real network scan result by ID.
    
    Args:
        scan_id: UUID of the scan
    
    Returns:
        Scan results
    """
    from core.db import get_database
    db = await get_database()
    result = await db.scan_results.find_one({"scan_id": scan_id, "mode": "real_network"})
    if not result:
        raise HTTPException(status_code=404, detail="Scan not found")
    
    return serialize_doc(result)


@router.get("/status/{scan_id}")
async def get_scan_status(scan_id: str):
    """
    Get current status of a running scan.
    
    Args:
        scan_id: UUID of the scan
    
    Returns:
        Current scan status
    """
    status = await ScanStatusDocument.find_one(ScanStatusDocument.scan_id == scan_id)
    if not status:
        raise HTTPException(status_code=404, detail="Scan status not found")
    
    return serialize_doc(status.dict())
