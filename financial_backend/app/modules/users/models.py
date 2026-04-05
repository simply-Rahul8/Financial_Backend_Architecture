"""
User models module.

This module defines the User model and Role enum for the application.
"""

from sqlmodel import SQLModel, Field
from datetime import datetime
from enum import Enum
from typing import Optional


class UserRole(str, Enum):
    """
    User role enumeration.
    
    Roles:
        VIEWER: Read-only access to financial records and dashboard
        ANALYST: Read access + filtered queries + insights
        ADMIN: Full CRUD + user management
    """
    VIEWER = "viewer"
    ANALYST = "analyst"
    ADMIN = "admin"


class User(SQLModel, table=True):
    """
    User database model.
    
    Attributes:
        id: Primary key
        name: User's full name
        email: Unique email address
        password_hash: Hashed password
        role: User role (viewer, analyst, admin)
        is_active: Whether the user account is active
        created_at: Account creation timestamp
    """
    
    __tablename__ = "users"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    email: str = Field(unique=True, index=True)
    password_hash: str
    role: UserRole = Field(default=UserRole.VIEWER)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class UserBase(SQLModel):
    """Base user schema with common attributes."""
    
    name: str
    email: str
    role: UserRole = UserRole.VIEWER
    is_active: bool = True


class UserCreate(UserBase):
    """Schema for creating a new user."""
    
    password: str


class UserUpdate(SQLModel):
    """Schema for updating a user."""
    
    name: Optional[str] = None
    email: Optional[str] = None
    password: Optional[str] = None
    role: Optional[UserRole] = None
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    """Schema for user response (excludes password)."""
    
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True
