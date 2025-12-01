"""Authentication middleware for FastAPI route protection."""

from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from models.user_mongo import UserDocument
from utils.auth_utils import decode_access_token

# HTTP Bearer token security scheme
security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> UserDocument:
    """Get the current authenticated user from JWT token.
    
    Args:
        credentials: HTTP Authorization credentials with Bearer token
        
    Returns:
        Current user document
        
    Raises:
        HTTPException: If token is invalid or user not found
    """
    token = credentials.credentials
    
    # Decode token
    payload = decode_access_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Get user email from token
    email: Optional[str] = payload.get("sub")
    if email is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Find user in database
    user = await UserDocument.find_one(UserDocument.email == email)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )
    
    return user


async def require_auth(
    current_user: UserDocument = Depends(get_current_user)
) -> UserDocument:
    """Dependency to require authentication for a route.
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        Current user document
    """
    return current_user


async def require_admin(
    current_user: UserDocument = Depends(get_current_user)
) -> UserDocument:
    """Dependency to require admin role for a route.
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        Current user document
        
    Raises:
        HTTPException: If user is not an admin
    """
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    return current_user


async def get_current_user_ws(token: Optional[str] = None) -> Optional[UserDocument]:
    """Get current user from WebSocket token (optional authentication).
    
    Args:
        token: Optional JWT token from WebSocket query parameter
        
    Returns:
        Current user document or None if not authenticated
    """
    if not token:
        return None
    
    try:
        payload = decode_access_token(token)
        if payload is None:
            return None
        
        email: Optional[str] = payload.get("sub")
        if email is None:
            return None
        
        user = await UserDocument.find_one(UserDocument.email == email)
        return user
        
    except Exception:
        return None
