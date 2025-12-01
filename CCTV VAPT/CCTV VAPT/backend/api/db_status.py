"""Database status endpoint."""

from fastapi import APIRouter, HTTPException

from core.db import mongo_connection

router = APIRouter()


@router.get("/db-status")
async def db_status():
    """Check MongoDB connection status."""
    try:
        if mongo_connection.is_connected():
            return {"status": "MongoDB Connected"}
        else:
            # Try to connect
            await mongo_connection.connect()
            return {"status": "MongoDB Connected"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"MongoDB Connection Failed: {str(e)}")
