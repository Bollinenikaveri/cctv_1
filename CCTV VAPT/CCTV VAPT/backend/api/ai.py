from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
import logging
from modules.sankalp_assistant import sankalp_assistant
from core.auth_middleware import get_current_user
from models.user_mongo import UserDocument

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/ai", tags=["ai"])

class ChatRequest(BaseModel):
    message: str
    device_id: Optional[str] = None
    scan_id: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    sources: List[Dict[str, Any]] = []
    context_used: bool

@router.post("/chat", response_model=ChatResponse)
async def chat_with_assistant(
    request: ChatRequest,
    current_user: UserDocument = Depends(get_current_user)
):
    """
    Chat with SankalpAI Security Assistant.
    Uses RAG (Retrieval-Augmented Generation) for context-aware responses.
    Optionally provide device_id to get device-specific answers.
    """
    try:
        context = None
        
        # Fetch device context if requested
        if request.device_id:
            from core.db import get_database
            db = await get_database()
            
            # Try to find device in devices collection
            device = await db.devices.find_one({"_id": request.device_id})
            
            if not device:
                # Fallback: Search in recent scan results
                pipeline = [
                    {"$unwind": "$devices"},
                    {"$match": {"devices._id": request.device_id}},
                    {"$sort": {"timestamp": -1}},
                    {"$limit": 1},
                    {"$project": {"devices": 1}}
                ]
                cursor = db.scan_results.aggregate(pipeline)
                result = await cursor.to_list(length=1)
                if result:
                    device = result[0].get('devices')

            if device:
                context = device
                logger.info(f"Loaded context for device {request.device_id}")
            else:
                logger.warning(f"Device {request.device_id} not found for context.")

        # Query SankalpAI assistant with RAG
        result = await sankalp_assistant.query_async(
            user_query=request.message,
            context=context,
            device_id=request.device_id
        )
        
        return ChatResponse(
            response=result.get("response", ""),
            sources=result.get("sources", []),
            context_used=result.get("context_used", False)
        )

    except Exception as e:
        logger.error(f"Chat endpoint error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/rebuild-index")
async def rebuild_index(
    force: bool = False,
    current_user: UserDocument = Depends(get_current_user)
):
    """
    Rebuild RAG index from MongoDB device data.
    Admin endpoint to manually trigger index rebuild.
    
    Args:
        force: If True, clear and rebuild entire index
    """
    try:
        result = await sankalp_assistant.build_index_from_db(force_rebuild=force)
        return result
    except Exception as e:
        logger.error(f"Index rebuild error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/index-status")
async def index_status(
    current_user: UserDocument = Depends(get_current_user)
):
    """
    Get status of RAG index.
    Returns information about indexed documents.
    """
    try:
        if not sankalp_assistant.collection:
            return {
                "status": "unavailable",
                "message": "Chroma DB not initialized",
                "document_count": 0
            }
        
        # Get collection stats
        count = sankalp_assistant.collection.count()
        
        return {
            "status": "active",
            "document_count": count,
            "collection_name": "cctv_devices",
            "embedding_model": "all-MiniLM-L6-v2" if sankalp_assistant.embedding_model else "none"
        }
    except Exception as e:
        logger.error(f"Index status error: {e}")
        return {
            "status": "error",
            "message": str(e),
            "document_count": 0
        }

