"""
Application configuration module.

This module contains all configuration settings for the application,
loaded from environment variables with sensible defaults.
"""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """
    Application settings class.
    
    Attributes:
        APP_NAME: Name of the application
        DEBUG: Debug mode flag
        DATABASE_URL: Database connection URL
        SECRET_KEY: Secret key for JWT token generation
        ALGORITHM: JWT algorithm
        ACCESS_TOKEN_EXPIRE_MINUTES: Token expiration time in minutes
        ADMIN_EMAIL: Default admin email
        ADMIN_PASSWORD: Default admin password
    """
    
    # Application
    APP_NAME: str = "Financial Backend API"
    DEBUG: bool = False
    
    # Database
    DATABASE_URL: str = "sqlite:///./financial_backend_v2.db"
    
    # Security (override via environment in production)
    SECRET_KEY: str = "your-secret-key-change-in-production-123456789"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30  # login returns expires_in as seconds (minutes * 60)
    
    # Default Admin
    ADMIN_EMAIL: str = "admin@example.com"
    ADMIN_PASSWORD: str = "admin123"
    
    class Config:
        """Pydantic config."""
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance.
    
    Returns:
        Settings: Application settings instance
    """
    return Settings()
