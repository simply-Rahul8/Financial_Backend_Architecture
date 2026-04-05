"""
JWT authentication module.

This module provides JWT token creation and verification functionality.
"""

from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from jose import JWTError, jwt
from pydantic import BaseModel
from app.core.config import get_settings

settings = get_settings()


class TokenData(BaseModel):
    """Token data schema."""
    
    user_id: Optional[int] = None
    email: Optional[str] = None
    role: Optional[str] = None


class TokenResponse(BaseModel):
    """Token response schema."""
    
    access_token: str
    token_type: str = "bearer"
    expires_in: int


def create_access_token(
    data: Dict[str, Any],
    expires_delta: Optional[timedelta] = None
) -> str:
    """
    Create a JWT access token.
    
    Args:
        data: Data to encode in the token
        expires_delta: Optional expiration time delta
        
    Returns:
        str: Encoded JWT token
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    
    return encoded_jwt


def decode_token(token: str) -> Optional[Dict[str, Any]]:
    """
    Decode and verify a JWT token.
    
    Args:
        token: JWT token to decode
        
    Returns:
        Optional[Dict]: Decoded token payload or None if invalid
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        return payload
    except JWTError:
        return None


def verify_token(token: str) -> Optional[TokenData]:
    """
    Verify a JWT token and extract user data.
    
    Args:
        token: JWT token to verify
        
    Returns:
        Optional[TokenData]: Token data or None if invalid
    """
    payload = decode_token(token)
    
    if payload is None:
        return None
    
    user_id = payload.get("user_id")
    email = payload.get("email")
    role = payload.get("role")
    
    if user_id is None:
        return None
    
    return TokenData(user_id=int(user_id), email=email, role=role)
