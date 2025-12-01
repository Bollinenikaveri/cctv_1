"""WebSocket authentication helper."""

from typing import Optional
from fastapi import WebSocket, status
from jose import JWTError, jwt

from core.config import get_settings
from models.user_mongo import UserDocument


async def get_current_user_ws(websocket: WebSocket, token: Optional[str] = None) -> Optional[UserDocument]:
    """Get current user from WebSocket token (optional authentication)."""
    if not token:
        return None
    
    try:
        settings = get_settings()
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        email: str = payload.get("sub")
        
        if email is None:
            return None
        
        user = await UserDocument.find_one(UserDocument.email == email)
        return user
        
    except JWTError:
        return None
