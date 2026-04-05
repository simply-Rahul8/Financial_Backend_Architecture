"""
User service module.

This module provides business logic for user management operations.
"""

from sqlmodel import Session, select
from typing import List, Optional
from app.modules.users.models import User, UserCreate, UserUpdate, UserRole
from app.modules.users.schemas import UserCreateSchema, UserUpdateSchema
from app.core.security import get_password_hash, verify_password
from app.core.exceptions import NotFoundException, ConflictException, BadRequestException


class UserService:
    """Service class for user operations."""
    
    def __init__(self, session: Session):
        """
        Initialize user service.
        
        Args:
            session: Database session
        """
        self.session = session
    
    def create_user(self, user_data: UserCreateSchema) -> User:
        """
        Create a new user.
        
        Args:
            user_data: User creation data
            
        Returns:
            User: Created user
            
        Raises:
            ConflictException: If email already exists
        """
        # Check if email exists
        existing = self.get_user_by_email(user_data.email)
        if existing:
            raise ConflictException(f"User with email '{user_data.email}' already exists")
        
        # Create user
        user = User(
            name=user_data.name,
            email=user_data.email,
            password_hash=get_password_hash(user_data.password),
            role=user_data.role,
            is_active=user_data.is_active
        )
        
        self.session.add(user)
        self.session.commit()
        self.session.refresh(user)
        
        return user
    
    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """
        Get user by ID.
        
        Args:
            user_id: User ID
            
        Returns:
            User or None if not found
        """
        return self.session.get(User, user_id)
    
    def get_user_by_email(self, email: str) -> Optional[User]:
        """
        Get user by email.
        
        Args:
            email: User email
            
        Returns:
            User or None if not found
        """
        statement = select(User).where(User.email == email)
        return self.session.exec(statement).first()
    
    def get_all_users(
        self,
        skip: int = 0,
        limit: int = 100,
        role: Optional[UserRole] = None
    ) -> tuple[List[User], int]:
        """
        Get all users with optional filtering.
        
        Args:
            skip: Number of records to skip
            limit: Maximum number of records to return
            role: Optional role filter
            
        Returns:
            tuple: (list of users, total count)
        """
        statement = select(User)
        
        if role:
            statement = statement.where(User.role == role)
        
        # Get total count
        total = len(self.session.exec(statement).all())
        
        # Apply pagination
        statement = statement.offset(skip).limit(limit)
        users = self.session.exec(statement).all()
        
        return users, total
    
    def update_user(self, user_id: int, user_data: UserUpdateSchema) -> User:
        """
        Update a user.
        
        Args:
            user_id: User ID
            user_data: User update data
            
        Returns:
            User: Updated user
            
        Raises:
            NotFoundException: If user not found
            ConflictException: If email already exists
        """
        user = self.get_user_by_id(user_id)
        if not user:
            raise NotFoundException(f"User with ID {user_id} not found")
        
        # Check email uniqueness if updating email
        if user_data.email and user_data.email != user.email:
            existing = self.get_user_by_email(user_data.email)
            if existing:
                raise ConflictException(f"Email '{user_data.email}' already in use")
            user.email = user_data.email
        
        # Update fields
        if user_data.name is not None:
            user.name = user_data.name
        if user_data.role is not None:
            user.role = user_data.role
        if user_data.is_active is not None:
            user.is_active = user_data.is_active
        if user_data.password is not None:
            user.password_hash = get_password_hash(user_data.password)
        
        self.session.add(user)
        self.session.commit()
        self.session.refresh(user)
        
        return user
    
    def delete_user(self, user_id: int) -> None:
        """
        Delete a user.
        
        Args:
            user_id: User ID
            
        Raises:
            NotFoundException: If user not found
        """
        user = self.get_user_by_id(user_id)
        if not user:
            raise NotFoundException(f"User with ID {user_id} not found")
        
        self.session.delete(user)
        self.session.commit()
    
    def verify_password(self, user: User, password: str) -> bool:
        """
        Verify user password.
        
        Args:
            user: User instance
            password: Plain text password
            
        Returns:
            bool: True if password matches
        """
        return verify_password(password, user.password_hash)
    
    def change_password(self, user_id: int, current_password: str, new_password: str) -> User:
        """
        Change user password.
        
        Args:
            user_id: User ID
            current_password: Current password
            new_password: New password
            
        Returns:
            User: Updated user
            
        Raises:
            NotFoundException: If user not found
            BadRequestException: If current password is incorrect
        """
        user = self.get_user_by_id(user_id)
        if not user:
            raise NotFoundException(f"User with ID {user_id} not found")
        
        if not self.verify_password(user, current_password):
            raise BadRequestException("Current password is incorrect")
        
        user.password_hash = get_password_hash(new_password)
        self.session.add(user)
        self.session.commit()
        self.session.refresh(user)
        
        return user
    
    def seed_admin_user(self, email: str, password: str, name: str = "Admin") -> User:
        """
        Seed admin user if not exists.
        
        Args:
            email: Admin email
            password: Admin password
            name: Admin name
            
        Returns:
            User: Admin user
        """
        existing = self.get_user_by_email(email)
        if existing:
            return existing
        
        admin = User(
            name=name,
            email=email,
            password_hash=get_password_hash(password),
            role=UserRole.ADMIN,
            is_active=True
        )
        
        self.session.add(admin)
        self.session.commit()
        self.session.refresh(admin)
        
        return admin
    
    def seed_analyst_user(self, email: str = "analyst@example.com", password: str = "analyst123", name: str = "Analyst") -> User:
        """
        Seed analyst user if not exists.
        
        Args:
            email: Analyst email
            password: Analyst password
            name: Analyst name
            
        Returns:
            User: Analyst user
        """
        existing = self.get_user_by_email(email)
        if existing:
            return existing
        
        analyst = User(
            name=name,
            email=email,
            password_hash=get_password_hash(password),
            role=UserRole.ANALYST,
            is_active=True
        )
        
        self.session.add(analyst)
        self.session.commit()
        self.session.refresh(analyst)
        
        return analyst
    
    def seed_viewer_user(self, email: str = "viewer@example.com", password: str = "viewer123", name: str = "Viewer") -> User:
        """
        Seed viewer user if not exists.
        
        Args:
            email: Viewer email
            password: Viewer password
            name: Viewer name
            
        Returns:
            User: Viewer user
        """
        existing = self.get_user_by_email(email)
        if existing:
            return existing
        
        viewer = User(
            name=name,
            email=email,
            password_hash=get_password_hash(password),
            role=UserRole.VIEWER,
            is_active=True
        )
        
        self.session.add(viewer)
        self.session.commit()
        self.session.refresh(viewer)
        
        return viewer
