"""User model for MongoDB authentication."""

from datetime import datetime
from typing import Optional
from beanie import Document, Indexed
from pydantic import EmailStr, Field


class UserDocument(Document):
    """User document for authentication and authorization."""
    
    name: str
    email: Indexed(EmailStr, unique=True)  # type: ignore
    password_hash: Optional[str] = None  # Optional for OAuth users
    role: str = Field(default="user")  # "admin" or "user"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_login: Optional[datetime] = None
    is_active: bool = Field(default=True)
    
    # OAuth fields
    oauth_provider: Optional[str] = None  # "google", "github", etc.
    oauth_id: Optional[str] = None  # Provider-specific user ID
    profile_picture: Optional[str] = None  # Profile image URL
    
    class Settings:
        name = "Users"
        
    class Config:
        json_schema_extra = {
            "example": {
                "name": "John Doe",
                "email": "john@example.com",
                "role": "user",
                "is_active": True
            }
        }
