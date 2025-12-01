"""Google OAuth authentication routes."""

import os
from datetime import datetime
from fastapi import APIRouter, HTTPException, status
from google.oauth2 import id_token
from google.auth.transport import requests
from pydantic import BaseModel

from models.user_mongo import UserDocument
from utils.auth_utils import create_access_token
from utils.email_utils import send_google_signin_alert
from utils.notification_helpers import should_send_login_alerts
from core.config import get_settings

router = APIRouter(prefix="/auth", tags=["GoogleAuth"])

settings = get_settings()


class GoogleAuthRequest(BaseModel):
    """Google OAuth token request."""
    token: str


class UserResponse(BaseModel):
    """User response model."""
    id: str
    name: str
    email: str
    role: str
    created_at: datetime
    last_login: datetime | None = None
    profile_picture: str | None = None


class TokenResponse(BaseModel):
    """Token response model."""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


import logging

# Configure logging
logger = logging.getLogger("uvicorn.error")


@router.post("/google", response_model=TokenResponse)
async def google_auth(request: GoogleAuthRequest):
    try:
        # Verify the token
        id_info = id_token.verify_oauth2_token(
            request.token,
            requests.Request(),
            settings.google_client_id,
            clock_skew_in_seconds=60
        )

        google_id = id_info.get("sub")
        email = id_info.get("email")
        name = id_info.get("name", "")
        picture = id_info.get("picture", "")
        
        if not google_id or not email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid token: missing required fields"
            )
        
        # Check if user already exists
        user = await UserDocument.find_one(UserDocument.email == email)
        
        if user:
            # Update existing user's last login and profile picture
            user.last_login = datetime.utcnow()
            if picture:
                user.profile_picture = picture
            
            # If user was created with email/password, link Google account
            if not user.oauth_provider:
                user.oauth_provider = "google"
                user.oauth_id = google_id
            
            await user.save()
        else:
            # Create new user with Google OAuth
            user = UserDocument(
                name=name,
                email=email,
                password_hash=None,  # No password for OAuth users
                role="user",
                oauth_provider="google",
                oauth_id=google_id,
                profile_picture=picture,
                created_at=datetime.utcnow(),
                last_login=datetime.utcnow(),
                is_active=True
            )
            await user.insert()
        
        # Create JWT access token
        access_token = create_access_token(data={"sub": user.email})
        
        # Send login alert email (non-blocking) - only if enabled in settings
        if should_send_login_alerts():
            try:
                await send_google_signin_alert(user.email, user.name)
            except Exception as e:
                # Log but don't fail the login if email fails
                print(f"Email alert failed: {str(e)}")
        
        # Return token and user info
        return TokenResponse(
            access_token=access_token,
            user=UserResponse(
                id=str(user.id),
                name=user.name,
                email=user.email,
                role=user.role,
                created_at=user.created_at,
                last_login=user.last_login,
                profile_picture=user.profile_picture
            )
        )
        
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        # Log and return other errors
        import traceback
        print(f"Google OAuth error: {str(e)}")
        print(traceback.format_exc())
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Google OAuth error: {str(e)}"
        )

