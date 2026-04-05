"""
Financial records tests.
"""

import pytest
from fastapi.testclient import TestClient
from decimal import Decimal

from app.modules.users.models import User


class TestFinancialRecords:
    """Test financial records endpoints."""
    
    @pytest.fixture
    def sample_record(self, client: TestClient, analyst_token: str):
        """Create a sample record for testing."""
        response = client.post(
            "/api/v1/records",
            headers={"Authorization": f"Bearer {analyst_token}"},
            json={
                "amount": 1000.00,
                "type": "income",
                "category": "Salary",
                "date": "2024-01-15",
                "notes": "Monthly salary"
            }
        )
        return response.json()
    
    def test_create_record_as_analyst(self, client: TestClient, analyst_token: str):
        """Test creating a record as analyst."""
        response = client.post(
            "/api/v1/records",
            headers={"Authorization": f"Bearer {analyst_token}"},
            json={
                "amount": 500.00,
                "type": "expense",
                "category": "Food",
                "date": "2024-01-20",
                "notes": "Grocery shopping"
            }
        )
        assert response.status_code == 201
        data = response.json()
        assert float(data["amount"]) == 500.00
        assert data["type"] == "expense"
        assert data["category"] == "Food"
    
    def test_create_record_as_viewer(self, client: TestClient, viewer_token: str):
        """Test creating a record as viewer (should fail)."""
        response = client.post(
            "/api/v1/records",
            headers={"Authorization": f"Bearer {viewer_token}"},
            json={
                "amount": 500.00,
                "type": "expense",
                "category": "Food",
                "date": "2024-01-20"
            }
        )
        assert response.status_code == 403
    
    def test_create_record_invalid_amount(self, client: TestClient, analyst_token: str):
        """Test creating a record with invalid amount."""
        response = client.post(
            "/api/v1/records",
            headers={"Authorization": f"Bearer {analyst_token}"},
            json={
                "amount": -100.00,
                "type": "expense",
                "category": "Food",
                "date": "2024-01-20"
            }
        )
        assert response.status_code == 422
    
    def test_list_records_as_viewer(self, client: TestClient, viewer_token: str, sample_record):
        """Test listing records as viewer."""
        response = client.get(
            "/api/v1/records",
            headers={"Authorization": f"Bearer {viewer_token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "records" in data
        assert "total" in data
    
    def test_list_records_with_filters(self, client: TestClient, analyst_token: str, sample_record):
        """Test listing records with filters."""
        response = client.get(
            "/api/v1/records?type=income&category=Salary",
            headers={"Authorization": f"Bearer {analyst_token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data["records"]) > 0
        assert all(r["type"] == "income" for r in data["records"])
    
    def test_get_record_by_id(self, client: TestClient, viewer_token: str, sample_record):
        """Test getting a record by ID."""
        record_id = sample_record["id"]
        response = client.get(
            f"/api/v1/records/{record_id}",
            headers={"Authorization": f"Bearer {viewer_token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == record_id
    
    def test_get_record_not_found(self, client: TestClient, viewer_token: str):
        """Test getting non-existent record."""
        response = client.get(
            "/api/v1/records/99999",
            headers={"Authorization": f"Bearer {viewer_token}"}
        )
        assert response.status_code == 404
    
    def test_update_own_record_as_analyst(self, client: TestClient, analyst_token: str, sample_record):
        """Test updating own record as analyst."""
        record_id = sample_record["id"]
        response = client.put(
            f"/api/v1/records/{record_id}",
            headers={"Authorization": f"Bearer {analyst_token}"},
            json={"amount": 1200.00, "notes": "Updated notes"}
        )
        assert response.status_code == 200
        data = response.json()
        assert float(data["amount"]) == 1200.00
        assert data["notes"] == "Updated notes"
    
    def test_update_other_record_as_analyst(self, client: TestClient, analyst_user: User, admin_token: str, analyst_token: str):
        """Test updating another user's record as analyst (should fail)."""
        # Admin creates a record
        response = client.post(
            "/api/v1/records",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={
                "amount": 500.00,
                "type": "expense",
                "category": "Utilities",
                "date": "2024-01-20"
            }
        )
        record_id = response.json()["id"]
        
        # Analyst tries to update it
        response = client.put(
            f"/api/v1/records/{record_id}",
            headers={"Authorization": f"Bearer {analyst_token}"},
            json={"amount": 600.00}
        )
        assert response.status_code == 403
    
    def test_update_record_as_admin(self, client: TestClient, admin_token: str, sample_record):
        """Test updating any record as admin."""
        record_id = sample_record["id"]
        response = client.put(
            f"/api/v1/records/{record_id}",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"amount": 1500.00}
        )
        assert response.status_code == 200
        data = response.json()
        assert float(data["amount"]) == 1500.00
    
    def test_delete_record_as_admin(self, client: TestClient, admin_token: str, sample_record):
        """Test deleting a record as admin."""
        record_id = sample_record["id"]
        response = client.delete(
            f"/api/v1/records/{record_id}",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 204
        
        # Verify record is deleted
        response = client.get(
            f"/api/v1/records/{record_id}",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 404
    
    def test_delete_record_as_analyst(self, client: TestClient, analyst_token: str, sample_record):
        """Test deleting a record as analyst (should fail - admin only)."""
        record_id = sample_record["id"]
        response = client.delete(
            f"/api/v1/records/{record_id}",
            headers={"Authorization": f"Bearer {analyst_token}"}
        )
        assert response.status_code == 403
    
    def test_get_categories(self, client: TestClient, viewer_token: str, sample_record):
        """Test getting categories."""
        response = client.get(
            "/api/v1/records/categories",
            headers={"Authorization": f"Bearer {viewer_token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "Salary" in data

    def test_analyst_list_only_own_records(
        self,
        client: TestClient,
        admin_token: str,
        analyst_token: str,
        analyst_user: User,
    ):
        """Analysts only see their own rows in list/total."""
        client.post(
            "/api/v1/records",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={
                "amount": 1.0,
                "type": "expense",
                "category": "AdminCat",
                "date": "2024-01-01",
            },
        )
        client.post(
            "/api/v1/records",
            headers={"Authorization": f"Bearer {analyst_token}"},
            json={
                "amount": 2.0,
                "type": "expense",
                "category": "AnalystCat",
                "date": "2024-01-02",
            },
        )
        response = client.get(
            "/api/v1/records",
            headers={"Authorization": f"Bearer {analyst_token}"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert len(data["records"]) == 1
        assert data["records"][0]["created_by"] == analyst_user.id

    def test_analyst_cannot_get_other_users_record(
        self, client: TestClient, admin_token: str, analyst_token: str
    ):
        """Analyst cannot read another user's record by ID."""
        response = client.post(
            "/api/v1/records",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={
                "amount": 99.0,
                "type": "expense",
                "category": "X",
                "date": "2024-01-20",
            },
        )
        record_id = response.json()["id"]
        response = client.get(
            f"/api/v1/records/{record_id}",
            headers={"Authorization": f"Bearer {analyst_token}"},
        )
        assert response.status_code == 403
