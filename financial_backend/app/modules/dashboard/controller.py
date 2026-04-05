"""
Dashboard controller module.

This module provides controller functions for dashboard endpoints.
"""

from sqlmodel import Session
from typing import Dict, Optional
from datetime import date
from app.modules.dashboard.service import DashboardService


class DashboardController:
    """Controller class for dashboard operations."""
    
    def __init__(self, session: Session):
        self.service = DashboardService(session)
    
    def get_summary(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        current_user: Optional[dict] = None
    ) -> Dict:
        return self.service.get_summary(start_date, end_date, current_user)
    
    def get_category_totals(
        self,
        record_type: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        current_user: Optional[dict] = None
    ) -> Dict[str, float]:
        from app.modules.records.models import RecordType
        
        type_filter = None
        if record_type:
            type_filter = RecordType(record_type)
        
        return self.service.get_category_totals(
            type_filter, start_date, end_date, current_user
        )
    
    def get_recent_activity(self, limit: int = 10, current_user: Optional[dict] = None) -> list:
        return self.service.get_recent_activity(limit, current_user)
    
    def get_monthly_trend(self, months: int = 12, current_user: Optional[dict] = None) -> list:
        return self.service.get_monthly_trend(months, current_user)
    
    def get_weekly_trend(self, weeks: int = 12, current_user: Optional[dict] = None) -> list:
        return self.service.get_weekly_trend(weeks, current_user)
    
    def get_full_dashboard(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        current_user: Optional[dict] = None
    ) -> Dict:
        return self.service.get_full_dashboard(start_date, end_date, current_user)
