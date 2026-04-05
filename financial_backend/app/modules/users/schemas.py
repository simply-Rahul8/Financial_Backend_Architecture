"""
User schemas module.

This module defines Pydantic schemas for user-related
request and response validation.
"""

from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional
from app.modules.users.models import UserRole


class UserBaseSchema(BaseModel):
    """Base user schema with common attributes."""
    
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    role: UserRole = UserRole.VIEWER
    is_active: bool = True


class UserCreateSchema(UserBaseSchema):
    """Schema for creating a new user."""
    
    password: str = Field(..., min_length=6, max_length=100)


class UserUpdateSchema(BaseModel):
    """Schema for updating a user."""
    
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    password: Optional[str] = Field(None, min_length=6, max_length=100)
    role: Optional[UserRole] = None
    is_active: Optional[bool] = None


class UserResponseSchema(BaseModel):
    """Schema for user response (excludes password)."""
    
    id: int
    name: str
    email: EmailStr
    role: UserRole
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class UserListResponseSchema(BaseModel):
    """Schema for list of users response."""
    
    users: list[UserResponseSchema]
    total: int


class ChangePasswordSchema(BaseModel):
    """Schema for changing password."""
    
    current_password: str
    new_password: str = Field(..., min_length=6, max_length=100)
