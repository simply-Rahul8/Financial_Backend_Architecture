"""
Pytest configuration and fixtures.
"""

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from app.main import app
from app.core.database import get_session
from app.modules.users.models import User, UserRole
from app.core.security import get_password_hash


# Create test database engine
TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)


def override_get_session():
    """Override get_session dependency for testing."""
    with Session(engine) as session:
        yield session


# Override the dependency
app.dependency_overrides[get_session] = override_get_session


@pytest.fixture(scope="function")
def client():
    """Create a test client with fresh database."""
    # Create tables
    SQLModel.metadata.create_all(engine)
    
    with TestClient(app) as test_client:
        yield test_client
    
    # Drop tables after test
    SQLModel.metadata.drop_all(engine)


@pytest.fixture(scope="function")
def session():
    """Create a database session for testing."""
    with Session(engine) as session:
        yield session


@pytest.fixture
def admin_user(session: Session):
    """Create an admin user for testing."""
    user = User(
        name="Admin User",
        email="admin@test.com",
        password_hash=get_password_hash("admin123"),
        role=UserRole.ADMIN,
        is_active=True
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@pytest.fixture
def analyst_user(session: Session):
    """Create an analyst user for testing."""
    user = User(
        name="Analyst User",
        email="analyst@test.com",
        password_hash=get_password_hash("analyst123"),
        role=UserRole.ANALYST,
        is_active=True
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@pytest.fixture
def viewer_user(session: Session):
    """Create a viewer user for testing."""
    user = User(
        name="Viewer User",
        email="viewer@test.com",
        password_hash=get_password_hash("viewer123"),
        role=UserRole.VIEWER,
        is_active=True
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@pytest.fixture
def inactive_user(session: Session):
    """Create an inactive user for testing."""
    user = User(
        name="Inactive User",
        email="inactive@test.com",
        password_hash=get_password_hash("inactive123"),
        role=UserRole.VIEWER,
        is_active=False
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@pytest.fixture
def admin_token(client: TestClient, admin_user: User):
    """Get admin authentication token."""
    response = client.post(
        "/api/v1/auth/login",
        data={"username": admin_user.email, "password": "admin123"}
    )
    return response.json()["access_token"]


@pytest.fixture
def analyst_token(client: TestClient, analyst_user: User):
    """Get analyst authentication token."""
    response = client.post(
        "/api/v1/auth/login",
        data={"username": analyst_user.email, "password": "analyst123"}
    )
    return response.json()["access_token"]


@pytest.fixture
def viewer_token(client: TestClient, viewer_user: User):
    """Get viewer authentication token."""
    response = client.post(
        "/api/v1/auth/login",
        data={"username": viewer_user.email, "password": "viewer123"}
    )
    return response.json()["access_token"]
