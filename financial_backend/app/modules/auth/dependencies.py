"""
Authentication dependencies module.

This module provides FastAPI dependencies for authentication
and role-based access control (RBAC).

RBAC (enforced via dependencies + service layer):
- VIEWER: read-only (all records/dashboard; no writes)
- ANALYST: read/create/update own records only; cannot delete
- ADMIN: full data access and user management

Use ``require_role(UserRole.X)`` for minimum role; higher roles satisfy lower requirements.
"""

from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlmodel import Session
from typing import Optional, Callable
from app.core.database import get_session
from app.core.exceptions import UnauthorizedException, ForbiddenException
from app.modules.auth.jwt import verify_token, TokenData
from app.modules.users.models import UserRole
from app.modules.users.service import UserService

# Security scheme for JWT token
security = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    session: Session = Depends(get_session)
) -> dict:
    """
    Get current authenticated user from JWT token.
    
    Args:
        credentials: HTTP authorization credentials
        session: Database session
        
    Returns:
        dict: Current user data
        
    Raises:
        UnauthorizedException: If authentication fails
    """
    if credentials is None:
        raise UnauthorizedException("Authentication required")
    
    token = credentials.credentials
    token_data = verify_token(token)
    
    if token_data is None:
        raise UnauthorizedException("Invalid or expired token")
    
    if token_data.user_id is None:
        raise UnauthorizedException("Invalid token payload")
    
    # Verify user exists and is active
    user_service = UserService(session)
    user = user_service.get_user_by_id(token_data.user_id)
    
    if user is None:
        raise UnauthorizedException("User not found")
    
    if not user.is_active:
        raise UnauthorizedException("User account is inactive")
    
    return {
        "id": user.id,
        "email": user.email,
        "name": user.name,
        "role": user.role.value
    }


def require_role(required_role: UserRole) -> Callable:
    """
    Create a dependency that requires a specific role.
    
    Args:
        required_role: Required user role
        
    Returns:
        Callable: Dependency function
    """
    def role_checker(
        current_user: dict = Depends(get_current_user)
    ) -> dict:
        """
        Check if current user has required role.
        
        Args:
            current_user: Current authenticated user
            
        Returns:
            dict: Current user data
            
        Raises:
            ForbiddenException: If user doesn't have required role
        """
        user_role = current_user.get("role")
        
        # Role hierarchy: ADMIN > ANALYST > VIEWER
        role_hierarchy = {
            UserRole.VIEWER: 1,
            UserRole.ANALYST: 2,
            UserRole.ADMIN: 3
        }
        
        current_role_level = role_hierarchy.get(UserRole(user_role), 0)
        required_role_level = role_hierarchy.get(required_role, 0)
        
        if current_role_level < required_role_level:
            raise ForbiddenException(
                f"Access denied. Required role: {required_role.value}"
            )
        
        return current_user
    
    return role_checker


# Common RBAC shortcuts (all delegate to ``require_role``)
require_analyst_or_higher = require_role(UserRole.ANALYST)
require_admin = require_role(UserRole.ADMIN)

