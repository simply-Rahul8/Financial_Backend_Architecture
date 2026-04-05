"""
Dashboard routes module.

This module defines API endpoints for dashboard summary and insights.
"""

from fastapi import APIRouter, Depends, Query
from sqlmodel import Session
from typing import Optional
from datetime import date
from app.core.database import get_session
from app.modules.dashboard.controller import DashboardController
from app.modules.auth.dependencies import get_current_user

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


def get_dashboard_controller(
    session: Session = Depends(get_session)
) -> DashboardController:
    """Dependency to get dashboard controller."""
    return DashboardController(session)


@router.get(
    "",
    summary="Get full dashboard",
    description="Get complete dashboard data including summary, categories, trends, and recent activity."
)
def get_full_dashboard(
    start_date: Optional[date] = Query(None, description="Filter by start date"),
    end_date: Optional[date] = Query(None, description="Filter by end date"),
    controller: DashboardController = Depends(get_dashboard_controller),
    current_user: dict = Depends(get_current_user)
):
    """
    Get full dashboard data.
    
    Args:
        start_date: Optional start date filter
        end_date: Optional end date filter
        controller: Dashboard controller instance
        current_user: Current authenticated user
        
    Returns:
        dict: Complete dashboard data
    """
    return controller.get_full_dashboard(start_date, end_date, current_user)


@router.get(
    "/summary",
    summary="Get financial summary",
    description="Get total income, expenses, and net balance."
)
def get_summary(
    start_date: Optional[date] = Query(None, description="Filter by start date"),
    end_date: Optional[date] = Query(None, description="Filter by end date"),
    controller: DashboardController = Depends(get_dashboard_controller),
    current_user: dict = Depends(get_current_user)
):
    """
    Get financial summary.
    
    Args:
        start_date: Optional start date filter
        end_date: Optional end date filter
        controller: Dashboard controller instance
        current_user: Current authenticated user
        
    Returns:
        dict: Summary with total_income, total_expenses, net_balance
    """
    return controller.get_summary(start_date, end_date, current_user)


@router.get(
    "/categories",
    summary="Get category totals",
    description="Get totals grouped by category."
)
def get_category_totals(
    type: Optional[str] = Query(None, description="Filter by type (income/expense)"),
    start_date: Optional[date] = Query(None, description="Filter by start date"),
    end_date: Optional[date] = Query(None, description="Filter by end date"),
    controller: DashboardController = Depends(get_dashboard_controller),
    current_user: dict = Depends(get_current_user)
):
    """
    Get category totals.
    
    Args:
        type: Optional type filter (income/expense)
        start_date: Optional start date filter
        end_date: Optional end date filter
        controller: Dashboard controller instance
        current_user: Current authenticated user
        
    Returns:
        dict: Category -> total mapping
    """
    return controller.get_category_totals(type, start_date, end_date, current_user)


@router.get(
    "/recent",
    summary="Get recent activity",
    description="Get the most recent financial records."
)
def get_recent_activity(
    limit: int = Query(10, ge=1, le=50, description="Number of records to return"),
    controller: DashboardController = Depends(get_dashboard_controller),
    current_user: dict = Depends(get_current_user)
):
    """
    Get recent activity.
    
    Args:
        limit: Number of records to return
        controller: Dashboard controller instance
        current_user: Current authenticated user
        
    Returns:
        list: Recent records
    """
    return controller.get_recent_activity(limit, current_user)


@router.get(
    "/trends/monthly",
    summary="Get monthly trend",
    description="Get monthly aggregated income and expenses."
)
def get_monthly_trend(
    months: int = Query(12, ge=1, le=24, description="Number of months"),
    controller: DashboardController = Depends(get_dashboard_controller),
    current_user: dict = Depends(get_current_user)
):
    """
    Get monthly trend.
    
    Args:
        months: Number of months to include
        controller: Dashboard controller instance
        current_user: Current authenticated user
        
    Returns:
        list: Monthly trend data
    """
    return controller.get_monthly_trend(months, current_user)


@router.get(
    "/trends/weekly",
    summary="Get weekly trend",
    description="Get weekly aggregated income and expenses."
)
def get_weekly_trend(
    weeks: int = Query(12, ge=1, le=52, description="Number of weeks"),
    controller: DashboardController = Depends(get_dashboard_controller),
    current_user: dict = Depends(get_current_user)
):
    """
    Get weekly trend.
    
    Args:
        weeks: Number of weeks to include
        controller: Dashboard controller instance
        current_user: Current authenticated user
        
    Returns:
        list: Weekly trend data
    """
    return controller.get_weekly_trend(weeks, current_user)
