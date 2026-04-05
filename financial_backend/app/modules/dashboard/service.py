"""
Dashboard service module.

This module provides business logic for dashboard summary and insights.
Aggregations use SQL (func.sum, group_by); analyst users only see their own rows.
"""

from sqlmodel import Session, select, func
from sqlalchemy import case
from typing import Dict, List, Optional
from datetime import date, datetime, timedelta
from app.modules.records.models import FinancialRecord, RecordType
from app.modules.records.service import _analyst_owner_scope_user_id


class DashboardService:
    """Service class for dashboard operations."""
    
    def __init__(self, session: Session):
        self.session = session

    def _scope_where(self, statement, current_user: dict):
        uid = _analyst_owner_scope_user_id(current_user)
        if uid is not None:
            return statement.where(FinancialRecord.created_by == uid)
        return statement
    
    def get_summary(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        current_user: Optional[dict] = None
    ) -> Dict:
        """
        Total income / expenses / balance via SQL sums (no Python-side reduction).
        """
        def base_stmt(record_type: RecordType):
            stmt = select(func.coalesce(func.sum(FinancialRecord.amount), 0)).where(
                FinancialRecord.type == record_type
            )
            if start_date is not None:
                stmt = stmt.where(FinancialRecord.date >= start_date)
            if end_date is not None:
                stmt = stmt.where(FinancialRecord.date <= end_date)
            if current_user is not None:
                stmt = self._scope_where(stmt, current_user)
            return stmt

        inc = self.session.exec(base_stmt(RecordType.INCOME)).first()
        exp = self.session.exec(base_stmt(RecordType.EXPENSE)).first()
        income = float(inc if inc is not None else 0)
        expenses = float(exp if exp is not None else 0)

        return {
            "total_income": income,
            "total_expenses": expenses,
            "net_balance": income - expenses
        }
    
    def get_category_totals(
        self,
        record_type: Optional[RecordType] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        current_user: Optional[dict] = None
    ) -> Dict[str, float]:
        statement = select(
            FinancialRecord.category,
            func.sum(FinancialRecord.amount)
        ).group_by(FinancialRecord.category)
        
        conditions = []
        if record_type is not None:
            conditions.append(FinancialRecord.type == record_type)
        if start_date is not None:
            conditions.append(FinancialRecord.date >= start_date)
        if end_date is not None:
            conditions.append(FinancialRecord.date <= end_date)
        
        if conditions:
            from sqlmodel import and_
            statement = statement.where(and_(*conditions))
        if current_user is not None:
            statement = self._scope_where(statement, current_user)
        
        results = self.session.exec(statement).all()
        return {category: float(total) for category, total in results}
    
    def get_recent_activity(self, limit: int = 10, current_user: Optional[dict] = None) -> List[Dict]:
        statement = select(FinancialRecord).order_by(
            FinancialRecord.created_at.desc()
        ).limit(limit)
        if current_user is not None:
            statement = self._scope_where(statement, current_user)
        
        records = self.session.exec(statement).all()
        return [
            {
                "id": r.id,
                "amount": float(r.amount),
                "type": r.type.value,
                "category": r.category,
                "date": r.date.isoformat(),
                "notes": r.notes,
                "created_by": r.created_by,
                "created_at": r.created_at.isoformat()
            }
            for r in records
        ]
    
    def get_monthly_trend(self, months: int = 12, current_user: Optional[dict] = None) -> List[Dict]:
        end_date = datetime.utcnow().date()
        start_date = end_date - timedelta(days=months * 30)
        
        month_key = func.strftime("%Y-%m", FinancialRecord.date).label("month")
        income_sum = func.sum(
            case((FinancialRecord.type == RecordType.INCOME, FinancialRecord.amount), else_=0)
        ).label("income")
        expense_sum = func.sum(
            case((FinancialRecord.type == RecordType.EXPENSE, FinancialRecord.amount), else_=0)
        ).label("expenses")
        
        statement = select(month_key, income_sum, expense_sum).where(
            FinancialRecord.date >= start_date
        ).group_by(month_key).order_by(month_key)
        
        if current_user is not None:
            statement = self._scope_where(statement, current_user)
        
        results = self.session.exec(statement).all()
        out: List[Dict] = []
        for row in results:
            m, inc, exp = row[0], row[1], row[2]
            out.append({
                "month": m,
                "income": float(inc or 0),
                "expenses": float(exp or 0)
            })
        return out
    
    def get_weekly_trend(self, weeks: int = 12, current_user: Optional[dict] = None) -> List[Dict]:
        end_date = datetime.utcnow().date()
        start_date = end_date - timedelta(weeks=weeks * 7)
        
        week_key = func.strftime("%Y-%W", FinancialRecord.date).label("week")
        income_sum = func.sum(
            case((FinancialRecord.type == RecordType.INCOME, FinancialRecord.amount), else_=0)
        ).label("income")
        expense_sum = func.sum(
            case((FinancialRecord.type == RecordType.EXPENSE, FinancialRecord.amount), else_=0)
        ).label("expenses")
        
        statement = select(week_key, income_sum, expense_sum).where(
            FinancialRecord.date >= start_date
        ).group_by(week_key).order_by(week_key)
        
        if current_user is not None:
            statement = self._scope_where(statement, current_user)
        
        results = self.session.exec(statement).all()
        out: List[Dict] = []
        for row in results:
            w, inc, exp = row[0], row[1], row[2]
            out.append({
                "week": w,
                "income": float(inc or 0),
                "expenses": float(exp or 0)
            })
        return out
    
    def get_full_dashboard(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        current_user: Optional[dict] = None
    ) -> Dict:
        return {
            "summary": self.get_summary(start_date, end_date, current_user),
            "income_by_category": self.get_category_totals(
                RecordType.INCOME, start_date, end_date, current_user
            ),
            "expenses_by_category": self.get_category_totals(
                RecordType.EXPENSE, start_date, end_date, current_user
            ),
            "recent_activity": self.get_recent_activity(10, current_user),
            "monthly_trend": self.get_monthly_trend(12, current_user),
            "weekly_trend": self.get_weekly_trend(12, current_user)
        }
