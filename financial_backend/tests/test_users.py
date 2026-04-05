"""
User management tests.
"""

import pytest
from fastapi.testclient import TestClient

from app.modules.users.models import User, UserRole


class TestUserManagement:
    """Test user management endpoints."""
    
    def test_create_user_as_admin(self, client: TestClient, admin_token: str):
        """Test creating a user as admin."""
        response = client.post(
            "/api/v1/users",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={
                "name": "New User",
                "email": "newuser@test.com",
                "password": "password123",
                "role": "viewer",
                "is_active": True
            }
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "New User"
        assert data["email"] == "newuser@test.com"
        assert data["role"] == "viewer"
    
    def test_create_user_as_analyst(self, client: TestClient, analyst_token: str):
        """Test creating a user as analyst (should fail)."""
        response = client.post(
            "/api/v1/users",
            headers={"Authorization": f"Bearer {analyst_token}"},
            json={
                "name": "New User",
                "email": "newuser@test.com",
                "password": "password123",
                "role": "viewer",
                "is_active": True
            }
        )
        assert response.status_code == 403
    
    def test_create_user_duplicate_email(self, client: TestClient, admin_token: str, admin_user: User):
        """Test creating a user with duplicate email."""
        response = client.post(
            "/api/v1/users",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={
                "name": "Duplicate User",
                "email": admin_user.email,
                "password": "password123",
                "role": "viewer",
                "is_active": True
            }
        )
        assert response.status_code == 409
    
    def test_list_users_as_admin(self, client: TestClient, admin_token: str):
        """Test listing users as admin."""
        response = client.get(
            "/api/v1/users",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "users" in data
        assert "total" in data
    
    def test_list_users_as_analyst(self, client: TestClient, analyst_token: str):
        """Test listing users as analyst (should fail)."""
        response = client.get(
            "/api/v1/users",
            headers={"Authorization": f"Bearer {analyst_token}"}
        )
        assert response.status_code == 403
    
    def test_get_current_user_profile(self, client: TestClient, admin_token: str, admin_user: User):
        """Test getting current user profile."""
        response = client.get(
            "/api/v1/users/me",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == admin_user.email
        assert data["id"] == admin_user.id
    
    def test_get_user_by_id_as_admin(self, client: TestClient, admin_token: str, analyst_user: User):
        """Test getting user by ID as admin."""
        response = client.get(
            f"/api/v1/users/{analyst_user.id}",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == analyst_user.id
    
    def test_get_user_by_id_not_found(self, client: TestClient, admin_token: str):
        """Test getting non-existent user."""
        response = client.get(
            "/api/v1/users/99999",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 404
    
    def test_update_user_as_admin(self, client: TestClient, admin_token: str, analyst_user: User):
        """Test updating a user as admin."""
        response = client.put(
            f"/api/v1/users/{analyst_user.id}",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"name": "Updated Name"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Name"
    
    def test_delete_user_as_admin(self, client: TestClient, admin_token: str, analyst_user: User):
        """Test deleting a user as admin."""
        response = client.delete(
            f"/api/v1/users/{analyst_user.id}",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 204
    
    def test_change_password(self, client: TestClient, admin_token: str, admin_user: User):
        """Test changing password."""
        response = client.post(
            "/api/v1/users/me/change-password",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={
                "current_password": "admin123",
                "new_password": "newpassword123"
            }
        )
        assert response.status_code == 200
        
        # Verify new password works
        response = client.post(
            "/api/v1/auth/login",
            data={"username": admin_user.email, "password": "newpassword123"}
        )
        assert response.status_code == 200
    
    def test_change_password_wrong_current(self, client: TestClient, admin_token: str):
        """Test changing password with wrong current password."""
        response = client.post(
            "/api/v1/users/me/change-password",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={
                "current_password": "wrongpassword",
                "new_password": "newpassword123"
            }
        )
        assert response.status_code == 400
