"""
Role-Based Access Control (RBAC) tests.
"""

import pytest
from fastapi.testclient import TestClient

from app.modules.users.models import User, UserRole


class TestRBAC:
    """Test role-based access control."""
    
    def test_viewer_can_read_records(self, client: TestClient, viewer_token: str):
        """Test VIEWER can read records."""
        response = client.get(
            "/api/v1/records",
            headers={"Authorization": f"Bearer {viewer_token}"}
        )
        assert response.status_code == 200
    
    def test_viewer_can_read_dashboard(self, client: TestClient, viewer_token: str):
        """Test VIEWER can read dashboard."""
        response = client.get(
            "/api/v1/dashboard",
            headers={"Authorization": f"Bearer {viewer_token}"}
        )
        assert response.status_code == 200
    
    def test_viewer_cannot_create_records(self, client: TestClient, viewer_token: str):
        """Test VIEWER cannot create records."""
        response = client.post(
            "/api/v1/records",
            headers={"Authorization": f"Bearer {viewer_token}"},
            json={
                "amount": 100.00,
                "type": "expense",
                "category": "Test",
                "date": "2024-01-20"
            }
        )
        assert response.status_code == 403
    
    def test_viewer_cannot_manage_users(self, client: TestClient, viewer_token: str):
        """Test VIEWER cannot manage users."""
        response = client.get(
            "/api/v1/users",
            headers={"Authorization": f"Bearer {viewer_token}"}
        )
        assert response.status_code == 403
    
    def test_analyst_can_read_records(self, client: TestClient, analyst_token: str):
        """Test ANALYST can read records."""
        response = client.get(
            "/api/v1/records",
            headers={"Authorization": f"Bearer {analyst_token}"}
        )
        assert response.status_code == 200
    
    def test_analyst_can_create_records(self, client: TestClient, analyst_token: str):
        """Test ANALYST can create records."""
        response = client.post(
            "/api/v1/records",
            headers={"Authorization": f"Bearer {analyst_token}"},
            json={
                "amount": 100.00,
                "type": "expense",
                "category": "Test",
                "date": "2024-01-20"
            }
        )
        assert response.status_code == 201
    
    def test_analyst_cannot_delete_records(self, client: TestClient, analyst_token: str):
        """Test ANALYST cannot delete records."""
        response = client.delete(
            "/api/v1/records/1",
            headers={"Authorization": f"Bearer {analyst_token}"}
        )
        assert response.status_code == 403
    
    def test_analyst_cannot_manage_users(self, client: TestClient, analyst_token: str):
        """Test ANALYST cannot manage users."""
        response = client.get(
            "/api/v1/users",
            headers={"Authorization": f"Bearer {analyst_token}"}
        )
        assert response.status_code == 403
    
    def test_admin_can_manage_users(self, client: TestClient, admin_token: str):
        """Test ADMIN can manage users."""
        response = client.get(
            "/api/v1/users",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 200
    
    def test_admin_can_create_records(self, client: TestClient, admin_token: str):
        """Test ADMIN can create records."""
        response = client.post(
            "/api/v1/records",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={
                "amount": 100.00,
                "type": "expense",
                "category": "Test",
                "date": "2024-01-20"
            }
        )
        assert response.status_code == 201
    
    def test_admin_can_delete_records(self, client: TestClient, admin_token: str, analyst_user: User):
        """Test ADMIN can delete records."""
        # First create a record
        response = client.post(
            "/api/v1/records",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={
                "amount": 100.00,
                "type": "expense",
                "category": "Test",
                "date": "2024-01-20"
            }
        )
        record_id = response.json()["id"]
        
        # Then delete it
        response = client.delete(
            f"/api/v1/records/{record_id}",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 204
    
    def test_role_hierarchy_admin_inherits_analyst(self, client: TestClient, admin_token: str):
        """Test ADMIN inherits ANALIST permissions."""
        # Admin should be able to do everything analyst can
        response = client.post(
            "/api/v1/records",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={
                "amount": 100.00,
                "type": "expense",
                "category": "Test",
                "date": "2024-01-20"
            }
        )
        assert response.status_code == 201
    
    def test_inactive_user_cannot_access(self, client: TestClient, inactive_user: User):
        """Test inactive user cannot access protected endpoints."""
        # Try to login
        response = client.post(
            "/api/v1/auth/login",
            data={"username": inactive_user.email, "password": "inactive123"}
        )
        assert response.status_code == 401
