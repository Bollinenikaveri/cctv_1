"""Unified scan orchestration API.

This module provides the main endpoint for running complete vulnerability scans
that integrate device discovery, ML predictions, and mitigation recommendations.
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
import uuid
import logging

from ml.ml_orchestrator import get_ml_orchestrator, MLOrchestrator
from utils.mitigation_engine import get_mitigation_engine, MitigationEngine
from modules.scanner_service import orchestrate_full_scan
from modules.real_network_scanner import get_real_network_scanner
from models.scan_status import ScanStatusDocument, ScanStatusEnum

from core.auth_middleware import get_current_user
from models.user_mongo import UserDocument
from utils.serializers import serialize_many
import ipaddress

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/scan", tags=["scan_orchestration"])


class ScanRequest(BaseModel):
    """Request model for orchestrated scan."""
    mode: str = Field("local", description="Scan mode: 'global' (Shodan) or 'local' (Nmap)")
    ip_range: Optional[str] = Field(None, description="IP range in CIDR notation or single IP (local mode)")
    vendor: Optional[str] = Field(None, description="Filter by vendor (e.g., Hikvision)")
    model: Optional[str] = Field(None, description="Filter by model")
    country: Optional[str] = Field(None, description="Filter by country (global mode)")
    max_devices: int = Field(100, ge=1, le=1000, description="Maximum devices to scan")
    scan_type: str = Field("full", description="Scan type: full, quick, or deep")


class ScanResponse(BaseModel):
    """Response model for orchestrated scan."""
    scan_id: str
    timestamp: str
    status: str
    summary: Dict[str, Any]
    devices: List[Dict[str, Any]]


@router.post("/orchestrated", response_model=ScanResponse)
async def run_orchestrated_scan(
    request: ScanRequest,
    ml_orchestrator: MLOrchestrator = Depends(get_ml_orchestrator),
    mitigation_engine: MitigationEngine = Depends(get_mitigation_engine),
    current_user: UserDocument = Depends(get_current_user)
):
    """
    Run a complete orchestrated scan with ML predictions and mitigation recommendations.
    
    This endpoint:
    1. Discovers devices using Nmap + Shodan + ONVIF
    2. Runs 4 ML models on each device
    3. Generates mitigation recommendations
    4. Returns unified results
    
    Args:
        request: Scan configuration
        ml_orchestrator: ML model orchestrator (injected)
        mitigation_engine: Mitigation recommendation engine (injected)
        current_user: Authenticated user (injected)
    
    Returns:
        Complete scan results with ML predictions and recommendations
    """
    scan_id = str(uuid.uuid4())
    timestamp = datetime.utcnow().isoformat() + "Z"
    
    logger.info(f"Starting {request.mode} scan {scan_id}")
    
    # Store initial scan status in MongoDB
    scan_status = ScanStatusDocument(
        scan_id=scan_id,
        status=ScanStatusEnum.RUNNING,
        started_at=datetime.utcnow(),
        total_devices=0,
        triggered_by=current_user.email,
        scan_type="orchestrated",
        current_task="Initializing scan..."
    )
    try:
        await scan_status.insert()
    except Exception as e:
        logger.warning(f"Failed to create scan status: {e}")
    
    try:
        # Step 1: Run scanner orchestration based on mode
        if request.mode == "global":
            logger.info("Step 1: Running GLOBAL scan (Shodan)...")
            scan_status.current_task = "Running Global Scan (Shodan)"
            await scan_status.save()
            
            scan_results = await orchestrate_full_scan(
                ip_range=None,  # Global mode doesn't use IP range
                vendor_filter=request.vendor,
                model_filter=request.model,
                max_devices=request.max_devices,
                mode="global",
                country_filter=request.country
            )
        else:  # local mode
            logger.info(f"Step 1: Running LOCAL scan (Nmap) for IP range: {request.ip_range}")
            scan_status.current_task = f"Running Local Scan (Nmap) on {request.ip_range}"
            await scan_status.save()

            scan_results = await orchestrate_full_scan(
                ip_range=request.ip_range,
                vendor_filter=request.vendor,
                model_filter=request.model,
                max_devices=request.max_devices,
                mode="local"
            )
        
        logger.info(f"Discovered {len(scan_results['devices'])} devices")
        
        # Step 2: Process each device with ML and mitigation
        processed_devices = []
        for idx, device in enumerate(scan_results["devices"]):
            logger.info(f"Processing device {idx + 1}/{len(scan_results['devices'])}: {device.get('ip_address')}")
            
            try:
                # Build ML features
                features = ml_orchestrator.build_features(device)
                
                # Run all 4 ML models
                ml_predictions = ml_orchestrator.predict_all(features)
                
                # Generate mitigation recommendations
                mitigation = mitigation_engine.generate_recommendations(
                    scan_row=device,
                    breach_prob=ml_predictions["breach_probability"],
                    attack_type=ml_predictions["attack_type"],
                    severity=ml_predictions["severity"],
                    future_vul=ml_predictions["future_vulnerability_label"]
                )
                
                # Combine all data
                device_result = {
                    "device_id": str(uuid.uuid4()),
                    "ip_address": device.get("ip_address"),
                    "port": device.get("port"),
                    "product": device.get("product"),
                    "version": device.get("version"),
                    "os": device.get("os"),
                    "country": device.get("country"),
                    "city": device.get("city"),
                    "latitude": device.get("latitude"),
                    "longitude": device.get("longitude"),
                    "isp": device.get("isp"),
                    "scan_results": device.get("scan_results", {}),
                    "vulnerabilities": device.get("vulnerabilities", {}),
                    "ml_predictions": ml_predictions,
                    "mitigation": mitigation
                }
                processed_devices.append(device_result)
                
            except Exception as e:
                logger.error(f"Failed to process device {device.get('ip_address')}: {e}")
                # Continue with next device
                continue
        
        logger.info(f"Successfully processed {len(processed_devices)} devices")
        
        # Step 3: Calculate summary statistics
        summary = {
            "total_devices": len(processed_devices),
            "vulnerable_devices": sum(
                1 for d in processed_devices 
                if d.get("vulnerabilities", {}).get("vuln_count", 0) > 0
            ),
            "critical_findings": sum(
                1 for d in processed_devices 
                if d.get("ml_predictions", {}).get("severity") == "Critical"
            ),
            "high_risk_devices": sum(
                1 for d in processed_devices 
                if d.get("ml_predictions", {}).get("risk_score", 0) >= 0.7
            ),
            "breach_probability_avg": round(
                sum(d.get("ml_predictions", {}).get("breach_probability", 0) for d in processed_devices) 
                / len(processed_devices) * 100, 1
            ) if processed_devices else 0
        }
        
        logger.info(f"Summary: {summary}")
        
        # Step 4: Update scan status
        try:
            scan_status.status = ScanStatusEnum.COMPLETED
            scan_status.completed_at = datetime.utcnow()
            scan_status.total_devices = len(processed_devices)
            scan_status.devices_scanned = len(processed_devices)
            scan_status.progress_percentage = 100
            scan_status.current_task = "Completed"
            await scan_status.save()
        except Exception as e:
            logger.warning(f"Failed to update scan status: {e}")
        
        # Step 5: Store in database
        # Note: ScanResultsDocument needs to be defined or we use raw insert if it doesn't exist.
        # Assuming ScanResultsDocument exists or we use get_database() for raw insert.
        # Since I imported ScanResultsDocument in previous step, I should use it if it exists.
        # But I haven't checked if ScanResultsDocument exists. 
        # Let's check if ScanResultsDocument exists in models/scan_results.py.
        # If not, I'll use get_database().
        
        # For now, I'll use get_database() to be safe as I haven't seen ScanResultsDocument definition.
        from core.db import get_database
        db = await get_database()
        
        scan_document = {
            "scan_id": scan_id,
            "mode": request.mode,
            "timestamp": timestamp,
            "request": request.dict(),
            "summary": summary,
            "devices": processed_devices,
            "status": "completed"
        }
        
        try:
            await db.scan_results.insert_one(scan_document)
            logger.info(f"Scan results saved to database")
        except Exception as e:
            logger.warning(f"Failed to save scan results to database: {e}")
        
        return ScanResponse(
            scan_id=scan_id,
            timestamp=timestamp,
            status="completed",
            summary=summary,
            devices=processed_devices
        )
        
    except Exception as e:
        logger.error(f"Scan failed: {e}", exc_info=True)
        
    except Exception as e:
        logger.error(f"Scan failed: {e}", exc_info=True)
        
        # Update scan status to failed
        try:
            # If scan_status was created
            if 'scan_status' in locals():
                scan_status.status = ScanStatusEnum.FAILED
                scan_status.completed_at = datetime.utcnow()
                scan_status.error_message = str(e)
                await scan_status.save()
        except:
            pass
        
        # Store error in database
        error_doc = {
            "scan_id": scan_id,
            "mode": request.mode,
            "timestamp": timestamp,
            "request": request.dict(),
            "status": "failed",
            "error": str(e)
        }
        try:
            from core.db import get_database
            db = await get_database()
            await db.scan_results.insert_one(error_doc)
        except:
            pass
        
        raise HTTPException(status_code=500, detail=f"Scan failed: {str(e)}")


@router.get("/orchestrated/{scan_id}")
async def get_scan_result(scan_id: str):
    """
    Retrieve a previous scan result by ID.
    
    Args:
        scan_id: UUID of the scan
    
    Returns:
        Scan results
    """
    from core.db import get_database
    db = await get_database()
    result = await db.scan_results.find_one({"scan_id": scan_id})
    if not result:
        raise HTTPException(status_code=404, detail="Scan not found")
    
    result.pop("_id", None)
    return result


@router.get("/orchestrated/recent")
async def get_recent_scans(limit: int = 10):
    """
    Get recent scan results.
    
    Args:
        limit: Maximum number of scans to return
    
    Returns:
        List of recent scans
    """
    from core.db import get_database
    db = await get_database()
    cursor = db.scan_results.find().sort("timestamp", -1).limit(limit)
    results = await cursor.to_list(length=limit)
    return {"items": serialize_many(results)}
