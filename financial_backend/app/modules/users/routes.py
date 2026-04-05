"""
User routes module.

This module defines API endpoints for user management.
"""

from fastapi import APIRouter, Depends, Query, status
from sqlmodel import Session
from typing import Optional
from app.core.database import get_session
from app.modules.users.controller import UserController
from app.modules.users.schemas import (
    UserCreateSchema,
    UserUpdateSchema,
    UserResponseSchema,
    UserListResponseSchema,
    ChangePasswordSchema
)
from app.modules.users.models import UserRole
from app.modules.auth.dependencies import get_current_user, require_admin

router = APIRouter(prefix="/users", tags=["Users"])


def get_user_controller(session: Session = Depends(get_session)) -> UserController:
    """Dependency to get user controller."""
    return UserController(session)


@router.post(
    "",
    response_model=UserResponseSchema,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new user",
    description="Create a new user. Only admins can create users."
)
def create_user(
    user_data: UserCreateSchema,
    controller: UserController = Depends(get_user_controller),
    current_user: dict = Depends(require_admin)
):
    """
    Create a new user.
    
    Args:
        user_data: User creation data
        controller: User controller instance
        current_user: Current authenticated admin user
        
    Returns:
        UserResponseSchema: Created user
    """
    return controller.create_user(user_data)


@router.get(
    "",
    response_model=UserListResponseSchema,
    summary="List all users",
    description="Get a paginated list of all users. Only admins can access."
)
def list_users(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records"),
    role: Optional[UserRole] = Query(None, description="Filter by role"),
    controller: UserController = Depends(get_user_controller),
    current_user: dict = Depends(require_admin)
):
    """
    Get all users with pagination and optional role filter.
    
    Args:
        skip: Number of records to skip
        limit: Maximum number of records
        role: Optional role filter
        controller: User controller instance
        current_user: Current authenticated admin user
        
    Returns:
        UserListResponseSchema: List of users with total count
    """
    return controller.get_all_users(skip, limit, role)


@router.get(
    "/me",
    response_model=UserResponseSchema,
    summary="Get current user profile",
    description="Get the profile of the currently authenticated user."
)
def get_current_user_profile(
    controller: UserController = Depends(get_user_controller),
    current_user: dict = Depends(get_current_user)
):
    """
    Get current user profile.
    
    Args:
        controller: User controller instance
        current_user: Current authenticated user
        
    Returns:
        UserResponseSchema: Current user profile
    """
    return controller.get_current_user(current_user["id"])


@router.get(
    "/{user_id}",
    response_model=UserResponseSchema,
    summary="Get user by ID",
    description="Get a specific user by ID. Only admins can access."
)
def get_user(
    user_id: int,
    controller: UserController = Depends(get_user_controller),
    current_user: dict = Depends(require_admin)
):
    """
    Get user by ID.
    
    Args:
        user_id: User ID
        controller: User controller instance
        current_user: Current authenticated admin user
        
    Returns:
        UserResponseSchema: User details
    """
    return controller.get_user_by_id(user_id)


@router.put(
    "/{user_id}",
    response_model=UserResponseSchema,
    summary="Update user",
    description="Update a user. Only admins can update users."
)
def update_user(
    user_id: int,
    user_data: UserUpdateSchema,
    controller: UserController = Depends(get_user_controller),
    current_user: dict = Depends(require_admin)
):
    """
    Update a user.
    
    Args:
        user_id: User ID
        user_data: User update data
        controller: User controller instance
        current_user: Current authenticated admin user
        
    Returns:
        UserResponseSchema: Updated user
    """
    return controller.update_user(user_id, user_data)


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete user",
    description="Delete a user. Only admins can delete users."
)
def delete_user(
    user_id: int,
    controller: UserController = Depends(get_user_controller),
    current_user: dict = Depends(require_admin)
):
    """
    Delete a user.
    
    Args:
        user_id: User ID
        controller: User controller instance
        current_user: Current authenticated admin user
    """
    controller.delete_user(user_id)


@router.post(
    "/me/change-password",
    response_model=UserResponseSchema,
    summary="Change current user password",
    description="Change the password of the currently authenticated user."
)
def change_password(
    password_data: ChangePasswordSchema,
    controller: UserController = Depends(get_user_controller),
    current_user: dict = Depends(get_current_user)
):
    """
    Change current user password.
    
    Args:
        password_data: Password change data
        controller: User controller instance
        current_user: Current authenticated user
        
    Returns:
        UserResponseSchema: Updated user
    """
    return controller.change_password(current_user["id"], password_data)
