"""
Authentication tests.
"""

import pytest
from fastapi.testclient import TestClient

from app.modules.users.models import User


class TestAuth:
    """Test authentication endpoints."""
    
    def test_login_success(self, client: TestClient, admin_user: User):
        """Test successful login."""
        response = client.post(
            "/api/v1/auth/login",
            data={"username": admin_user.email, "password": "admin123"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert "expires_in" in data
    
    def test_login_invalid_credentials(self, client: TestClient, admin_user: User):
        """Test login with invalid credentials."""
        response = client.post(
            "/api/v1/auth/login",
            data={"username": admin_user.email, "password": "wrongpassword"}
        )
        assert response.status_code == 401
        assert "detail" in response.json()
    
    def test_login_inactive_user(self, client: TestClient, inactive_user: User):
        """Test login with inactive user."""
        response = client.post(
            "/api/v1/auth/login",
            data={"username": inactive_user.email, "password": "inactive123"}
        )
        assert response.status_code == 401
        assert "inactive" in response.json()["detail"].lower()
    
    def test_login_nonexistent_user(self, client: TestClient):
        """Test login with non-existent user."""
        response = client.post(
            "/api/v1/auth/login",
            data={"username": "nonexistent@test.com", "password": "password123"}
        )
        assert response.status_code == 401
    
    def test_logout(self, client: TestClient, admin_token: str):
        """JWT logout is client-side only; API returns 204 with no body."""
        response = client.post(
            "/api/v1/auth/logout",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 204
        assert response.text == ""
    
    def test_access_protected_without_token(self, client: TestClient):
        """Test accessing protected endpoint without token."""
        response = client.get("/api/v1/users/me")
        assert response.status_code == 401
    
    def test_access_protected_with_invalid_token(self, client: TestClient):
        """Test accessing protected endpoint with invalid token."""
        response = client.get(
            "/api/v1/users/me",
            headers={"Authorization": "Bearer invalid_token"}
        )
        assert response.status_code == 401
