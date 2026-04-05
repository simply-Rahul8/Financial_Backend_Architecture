"""
User controller module.

This module provides controller functions for user management endpoints.
"""

from sqlmodel import Session
from typing import List, Optional
from app.modules.users.service import UserService
from app.modules.users.schemas import (
    UserCreateSchema,
    UserUpdateSchema,
    UserResponseSchema,
    UserListResponseSchema,
    ChangePasswordSchema
)
from app.modules.users.models import User, UserRole


class UserController:
    """Controller class for user operations."""
    
    def __init__(self, session: Session):
        """
        Initialize user controller.
        
        Args:
            session: Database session
        """
        self.service = UserService(session)
    
    def create_user(self, user_data: UserCreateSchema) -> UserResponseSchema:
        """
        Create a new user.
        
        Args:
            user_data: User creation data
            
        Returns:
            UserResponseSchema: Created user response
        """
        user = self.service.create_user(user_data)
        return UserResponseSchema.model_validate(user)
    
    def get_user_by_id(self, user_id: int) -> UserResponseSchema:
        """
        Get user by ID.
        
        Args:
            user_id: User ID
            
        Returns:
            UserResponseSchema: User response
            
        Raises:
            NotFoundException: If user not found
        """
        user = self.service.get_user_by_id(user_id)
        if not user:
            from app.core.exceptions import NotFoundException
            raise NotFoundException(f"User with ID {user_id} not found")
        return UserResponseSchema.model_validate(user)
    
    def get_all_users(
        self,
        skip: int = 0,
        limit: int = 100,
        role: Optional[UserRole] = None
    ) -> UserListResponseSchema:
        """
        Get all users with optional filtering.
        
        Args:
            skip: Number of records to skip
            limit: Maximum number of records to return
            role: Optional role filter
            
        Returns:
            UserListResponseSchema: List of users with total count
        """
        users, total = self.service.get_all_users(skip, limit, role)
        return UserListResponseSchema(
            users=[UserResponseSchema.model_validate(user) for user in users],
            total=total
        )
    
    def update_user(self, user_id: int, user_data: UserUpdateSchema) -> UserResponseSchema:
        """
        Update a user.
        
        Args:
            user_id: User ID
            user_data: User update data
            
        Returns:
            UserResponseSchema: Updated user response
        """
        user = self.service.update_user(user_id, user_data)
        return UserResponseSchema.model_validate(user)
    
    def delete_user(self, user_id: int) -> None:
        """
        Delete a user.
        
        Args:
            user_id: User ID
        """
        self.service.delete_user(user_id)
    
    def change_password(
        self,
        user_id: int,
        password_data: ChangePasswordSchema
    ) -> UserResponseSchema:
        """
        Change user password.
        
        Args:
            user_id: User ID
            password_data: Password change data
            
        Returns:
            UserResponseSchema: Updated user response
        """
        user = self.service.change_password(
            user_id,
            password_data.current_password,
            password_data.new_password
        )
        return UserResponseSchema.model_validate(user)
    
    def get_current_user(self, user_id: int) -> UserResponseSchema:
        """
        Get current user profile.
        
        Args:
            user_id: Current user ID
            
        Returns:
            UserResponseSchema: User response
        """
        return self.get_user_by_id(user_id)
