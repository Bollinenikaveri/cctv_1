"""WebSocket API for real-time scan status updates."""

import json
import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, Query
from typing import Optional

from models.scan_status import ScanStatusDocument
from modules.scan_runner_extended import register_websocket, unregister_websocket
from core.auth_middleware import get_current_user_ws
from utils.serializers import serialize_one

router = APIRouter(prefix="/ws", tags=["WebSocket"])
logger = logging.getLogger(__name__)


class ConnectionManager:
    """Manage WebSocket connections for scan status updates."""
    
    def __init__(self):
        self.active_connections: dict[str, list[WebSocket]] = {}
    
    async def connect(self, scan_id: str, websocket: WebSocket):
        """Connect a WebSocket client to a specific scan."""
        await websocket.accept()
        if scan_id not in self.active_connections:
            self.active_connections[scan_id] = []
        self.active_connections[scan_id].append(websocket)
        logger.info(f"WebSocket connected for scan: {scan_id}")
    
    def disconnect(self, scan_id: str, websocket: WebSocket):
        """Disconnect a WebSocket client."""
        if scan_id in self.active_connections:
            if websocket in self.active_connections[scan_id]:
                self.active_connections[scan_id].remove(websocket)
            if not self.active_connections[scan_id]:
                del self.active_connections[scan_id]
        logger.info(f"WebSocket disconnected for scan: {scan_id}")
    
    async def send_personal_message(self, message: str, websocket: WebSocket):
        """Send a message to a specific WebSocket client."""
        await websocket.send_text(message)
    
    async def broadcast(self, scan_id: str, message: dict):
        """Broadcast a message to all clients connected to a scan."""
        if scan_id in self.active_connections:
            disconnected = []
            for connection in self.active_connections[scan_id]:
                try:
                    await connection.send_json(message)
                except Exception as e:
                    logger.error(f"Failed to send message to WebSocket: {e}")
                    disconnected.append(connection)
            
            # Remove disconnected clients
            for conn in disconnected:
                self.disconnect(scan_id, conn)


manager = ConnectionManager()


@router.websocket("/scan-status/{scan_id}")
async def websocket_scan_status(
    websocket: WebSocket,
    scan_id: str,
    token: Optional[str] = Query(None)
):
    """WebSocket endpoint for real-time scan status updates.
    
    Connect to this endpoint to receive live updates for a specific scan.
    
    Events:
    - scan_started: Scan has begun
    - port_scanned: Port scan completed
    - device_discovered: New device discovered
    - vulnerability_found: Vulnerability detected
    - scan_progress: Progress update
    - scan_completed: Scan finished successfully
    - scan_failed: Scan failed with error
    
    Example client code:
    ```javascript
    const ws = new WebSocket('ws://localhost:8000/api/v1/ws/scan-status/scan_123?token=YOUR_JWT_TOKEN');
    ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        console.log('Scan event:', data);
    };
    ```
    """
    await manager.connect(scan_id, websocket)
    
    # Register with scan runner for broadcasting
    register_websocket(scan_id, websocket)
    
    try:
        # Send initial scan status
        scan_status = await ScanStatusDocument.find_one(
            ScanStatusDocument.scan_id == scan_id
        )
        
        if scan_status:
            await websocket.send_json({
                "event_type": "initial_status",
                "message": "Connected to scan status stream",
                "data": serialize_one(scan_status.dict())
            })
        else:
            await websocket.send_json({
                "event_type": "error",
                "message": "Scan not found",
                "data": {"scan_id": scan_id}
            })
        
        # Keep connection alive and listen for client messages
        while True:
            try:
                # Wait for client messages (e.g., ping/pong for keep-alive)
                data = await websocket.receive_text()
                
                # Handle client commands
                try:
                    command = json.loads(data)
                    
                    if command.get("type") == "ping":
                        await websocket.send_json({"type": "pong"})
                    
                    elif command.get("type") == "get_status":
                        # Send current status
                        scan_status = await ScanStatusDocument.find_one(
                            ScanStatusDocument.scan_id == scan_id
                        )
                        if scan_status:
                            await websocket.send_json({
                                "event_type": "status_update",
                                "data": serialize_one(scan_status.dict())
                            })
                
                except json.JSONDecodeError:
                    pass  # Ignore invalid JSON
                    
            except WebSocketDisconnect:
                break
            except Exception as e:
                logger.error(f"WebSocket error: {e}")
                break
    
    finally:
        manager.disconnect(scan_id, websocket)
        unregister_websocket(scan_id)


@router.websocket("/scan-feed")
async def websocket_scan_feed(
    websocket: WebSocket,
    token: Optional[str] = Query(None)
):
    """WebSocket endpoint for global scan activity feed.
    
    Receives updates for all active scans (admin/monitoring view).
    """
    await websocket.accept()
    
    try:
        # Send initial message
        await websocket.send_json({
            "event_type": "connected",
            "message": "Connected to global scan feed"
        })
        
        # Keep connection alive
        while True:
            try:
                data = await websocket.receive_text()
                
                # Handle ping/pong
                try:
                    command = json.loads(data)
                    if command.get("type") == "ping":
                        await websocket.send_json({"type": "pong"})
                except json.JSONDecodeError:
                    pass
                    
            except WebSocketDisconnect:
                break
            except Exception as e:
                logger.error(f"WebSocket error: {e}")
                break
    
    finally:
        logger.info("WebSocket disconnected from global scan feed")
