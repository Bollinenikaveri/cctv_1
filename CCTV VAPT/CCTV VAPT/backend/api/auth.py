"""Authentication API routes."""

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel, EmailStr, Field

from models.user_mongo import UserDocument
from utils.auth_utils import (
    hash_password,
    verify_password,
    validate_password_strength,
    create_access_token,
)
from core.auth_middleware import get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])


# Request/Response Models
class SignupRequest(BaseModel):
    """User signup request."""
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=8)


class LoginRequest(BaseModel):
    """User login request."""
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """User response model."""
    id: str
    name: str
    email: str
    role: str
    created_at: datetime
    last_login: Optional[datetime] = None


class TokenResponse(BaseModel):
    """Token response model."""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class MessageResponse(BaseModel):
    """Generic message response."""
    message: str
    success: bool = True


@router.post("/signup", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def signup(request: SignupRequest):
    """Register a new user.
    
    Args:
        request: Signup request with name, email, and password
        
    Returns:
        JWT token and user information
        
    Raises:
        HTTPException: If email already exists or password is weak
    """
    # Check if user already exists
    existing_user = await UserDocument.find_one(UserDocument.email == request.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Validate password strength
    is_valid, error_msg = validate_password_strength(request.password)
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_msg
        )
    
    # Hash password
    password_hash = hash_password(request.password)
    
    # Create user
    user = UserDocument(
        name=request.name,
        email=request.email,
        password_hash=password_hash,
        role="user",
        created_at=datetime.utcnow(),
        last_login=datetime.utcnow()
    )
    
    await user.insert()
    
    # Create access token
    access_token = create_access_token(data={"sub": user.email})
    
    # Return token and user info
    return TokenResponse(
        access_token=access_token,
        user=UserResponse(
            id=str(user.id),
            name=user.name,
            email=user.email,
            role=user.role,
            created_at=user.created_at,
            last_login=user.last_login
        )
    )


@router.post("/login", response_model=TokenResponse)
async def login(request: LoginRequest):
    """Authenticate a user and return JWT token.
    
    Args:
        request: Login request with email and password
        
    Returns:
        JWT token and user information
        
    Raises:
        HTTPException: If credentials are invalid
    """
    # Find user by email
    user = await UserDocument.find_one(UserDocument.email == request.email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Verify password
    if not verify_password(request.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )
    
    # Update last login
    user.last_login = datetime.utcnow()
    await user.save()
    
    # Create access token
    access_token = create_access_token(data={"sub": user.email})
    
    # Return token and user info
    return TokenResponse(
        access_token=access_token,
        user=UserResponse(
            id=str(user.id),
            name=user.name,
            email=user.email,
            role=user.role,
            created_at=user.created_at,
            last_login=user.last_login
        )
    )


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: UserDocument = Depends(get_current_user)):
    """Get current authenticated user information.
    
    Args:
        current_user: Current authenticated user from dependency
        
    Returns:
        User information
    """
    return UserResponse(
        id=str(current_user.id),
        name=current_user.name,
        email=current_user.email,
        role=current_user.role,
        created_at=current_user.created_at,
        last_login=current_user.last_login
    )


@router.post("/logout", response_model=MessageResponse)
async def logout(current_user: UserDocument = Depends(get_current_user)):
    """Logout current user.
    
    Note: Since we're using JWT tokens, actual logout happens on the client side
    by removing the token. This endpoint is mainly for logging purposes.
    
    Args:
        current_user: Current authenticated user from dependency
        
    Returns:
        Success message
    """
    return MessageResponse(
        message="Successfully logged out",
        success=True
    )
