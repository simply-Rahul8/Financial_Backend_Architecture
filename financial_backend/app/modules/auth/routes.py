"""
Authentication routes module.

This module defines API endpoints for authentication (login/logout).
"""

from fastapi import APIRouter, Depends, status
from fastapi.responses import Response
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session
from datetime import timedelta
from app.core.database import get_session
from app.core.config import get_settings
from app.core.exceptions import UnauthorizedException
from app.modules.auth.jwt import create_access_token, TokenResponse
from app.modules.users.service import UserService

router = APIRouter(prefix="/auth", tags=["Authentication"])

settings = get_settings()


def get_user_service(session: Session = Depends(get_session)) -> UserService:
    """Dependency to get user service."""
    return UserService(session)


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Login user",
    description="Authenticate user and return JWT access token."
)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    user_service: UserService = Depends(get_user_service)
):
    """
    Login user with email and password.
    
    Args:
        form_data: OAuth2 password request form (username=email, password)
        user_service: User service instance
        
    Returns:
        TokenResponse: JWT access token
        
    Raises:
        UnauthorizedException: If credentials are invalid
    """
    # Find user by email
    user = user_service.get_user_by_email(form_data.username)
    
    if not user:
        raise UnauthorizedException("Invalid email or password")
    
    if not user.is_active:
        raise UnauthorizedException("User account is inactive")
    
    # Verify password
    if not user_service.verify_password(user, form_data.password):
        raise UnauthorizedException("Invalid email or password")
    
    # Create access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={
            "user_id": user.id,
            "email": user.email,
            "role": user.role.value
        },
        expires_delta=access_token_expires
    )
    
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )


@router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Logout (client-side only)",
    description=(
        "JWT access tokens are stateless; the server does not track sessions. "
        "Discard the token in the client (e.g. remove from localStorage). "
        "This endpoint returns no body."
    ),
    response_class=Response,
)
def logout():
    """No-op for compatibility; clients must delete the token locally."""
    return Response(status_code=status.HTTP_204_NO_CONTENT)
