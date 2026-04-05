"""
Dashboard tests.
"""

import pytest
from fastapi.testclient import TestClient


class TestDashboard:
    """Test dashboard endpoints."""
    
    @pytest.fixture
    def sample_records(self, client: TestClient, analyst_token: str):
        """Create sample records for dashboard testing."""
        records = [
            {"amount": 5000.00, "type": "income", "category": "Salary", "date": "2024-01-15"},
            {"amount": 1000.00, "type": "expense", "category": "Rent", "date": "2024-01-10"},
            {"amount": 500.00, "type": "expense", "category": "Food", "date": "2024-01-12"},
        ]
        for record in records:
            client.post(
                "/api/v1/records",
                headers={"Authorization": f"Bearer {analyst_token}"},
                json=record
            )
    
    def test_get_full_dashboard_as_viewer(self, client: TestClient, viewer_token: str, sample_records):
        """Test getting full dashboard as viewer."""
        response = client.get(
            "/api/v1/dashboard",
            headers={"Authorization": f"Bearer {viewer_token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "summary" in data
        assert "income_by_category" in data
        assert "expenses_by_category" in data
        assert "recent_activity" in data
        assert "monthly_trend" in data
        assert "weekly_trend" in data
    
    def test_get_summary(self, client: TestClient, viewer_token: str, sample_records):
        """Test getting summary."""
        response = client.get(
            "/api/v1/dashboard/summary",
            headers={"Authorization": f"Bearer {viewer_token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "total_income" in data
        assert "total_expenses" in data
        assert "net_balance" in data
        assert data["total_income"] == 5000.00
        assert data["total_expenses"] == 1500.00
        assert data["net_balance"] == 3500.00
    
    def test_get_category_totals(self, client: TestClient, viewer_token: str, sample_records):
        """Test getting category totals."""
        response = client.get(
            "/api/v1/dashboard/categories?type=expense",
            headers={"Authorization": f"Bearer {viewer_token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "Rent" in data
        assert "Food" in data
        assert data["Rent"] == 1000.00
        assert data["Food"] == 500.00
    
    def test_get_recent_activity(self, client: TestClient, viewer_token: str, sample_records):
        """Test getting recent activity."""
        response = client.get(
            "/api/v1/dashboard/recent?limit=5",
            headers={"Authorization": f"Bearer {viewer_token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) <= 5
    
    def test_get_monthly_trend(self, client: TestClient, viewer_token: str, sample_records):
        """Test getting monthly trend."""
        response = client.get(
            "/api/v1/dashboard/trends/monthly?months=12",
            headers={"Authorization": f"Bearer {viewer_token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_get_weekly_trend(self, client: TestClient, viewer_token: str, sample_records):
        """Test getting weekly trend."""
        response = client.get(
            "/api/v1/dashboard/trends/weekly?weeks=12",
            headers={"Authorization": f"Bearer {viewer_token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_dashboard_with_date_filter(self, client: TestClient, viewer_token: str, sample_records):
        """Test dashboard with date filters."""
        response = client.get(
            "/api/v1/dashboard/summary?start_date=2024-01-01&end_date=2024-12-31",
            headers={"Authorization": f"Bearer {viewer_token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "total_income" in data
