"""
Main application module.

This module initializes the FastAPI application, registers routes,
and handles startup/shutdown events.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core.config import get_settings
from app.core.database import init_db, get_session
from app.core.exceptions import register_exception_handlers
from app.core.seeding import run_all_seeding
from app.modules.users.routes import router as users_router
from app.modules.auth.routes import router as auth_router
from app.modules.records.routes import router as records_router
from app.modules.dashboard.routes import router as dashboard_router

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.
    
    Handles startup and shutdown events.
    """
    # Startup
    print("Starting up...")
    
    # Initialize database
    init_db()
    
    # Seed users and dummy records
    session = next(get_session())
    try:
        results = run_all_seeding(session)
        print(f"Seeded users: admin ({results['users']['admin']['email']}), "
              f"analyst ({results['users']['analyst']['email']}), "
              f"viewer ({results['users']['viewer']['email']})")
        if results['records_count'] > 0:
            print(f"Seeded {results['records_count']} dummy records")
    finally:
        session.close()
    
    print("Application started successfully!")
    
    yield
    
    # Shutdown
    print("Shutting down...")


def create_application() -> FastAPI:
    """
    Create and configure the FastAPI application.
    
    Returns:
        FastAPI: Configured application instance
    """
    app = FastAPI(
        title=settings.APP_NAME,
        description="A production-ready financial backend API with JWT authentication and RBAC",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan
    )
    
    # Register CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Register exception handlers
    register_exception_handlers(app)
    
    # Register routers
    app.include_router(auth_router, prefix="/api/v1")
    app.include_router(users_router, prefix="/api/v1")
    app.include_router(records_router, prefix="/api/v1")
    app.include_router(dashboard_router, prefix="/api/v1")
    
    return app


# Create application instance
app = create_application()


@app.get("/", tags=["Health"])
def root():
    """
    Root endpoint - API health check.
    
    Returns:
        dict: API information
    """
    return {
        "name": settings.APP_NAME,
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs"
    }


@app.get("/health", tags=["Health"])
def health_check():
    """
    Health check endpoint.
    
    Returns:
        dict: Health status
    """
    return {"status": "healthy"}
