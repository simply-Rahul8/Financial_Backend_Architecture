"""
Financial records routes module.

This module defines API endpoints for financial record management.
"""

from fastapi import APIRouter, Depends, Query, status
from sqlmodel import Session
from typing import Optional
from datetime import date
from decimal import Decimal
from app.core.database import get_session
from app.modules.records.controller import FinancialRecordController
from app.modules.records.schemas import (
    FinancialRecordCreateSchema,
    FinancialRecordUpdateSchema,
    FinancialRecordResponseSchema,
    FinancialRecordListResponseSchema,
    FinancialRecordFilterSchema
)
from app.modules.records.models import RecordType
from app.modules.auth.dependencies import (
    get_current_user,
    require_analyst_or_higher,
    require_admin,
)

router = APIRouter(prefix="/records", tags=["Financial Records"])


def get_record_controller(
    session: Session = Depends(get_session)
) -> FinancialRecordController:
    """Dependency to get record controller."""
    return FinancialRecordController(session)


@router.post(
    "",
    response_model=FinancialRecordResponseSchema,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new financial record",
    description="Create a new income or expense record."
)
def create_record(
    record_data: FinancialRecordCreateSchema,
    controller: FinancialRecordController = Depends(get_record_controller),
    current_user: dict = Depends(require_analyst_or_higher)
):
    """
    Create a new financial record.
    
    Args:
        record_data: Record creation data
        controller: Record controller instance
        current_user: Current authenticated user
        
    Returns:
        FinancialRecordResponseSchema: Created record
    """
    return controller.create_record(record_data, current_user["id"])


@router.get(
    "",
    response_model=FinancialRecordListResponseSchema,
    summary="List financial records",
    description="Get a paginated list of financial records with filtering."
)
def list_records(
    start_date: Optional[date] = Query(None, description="Filter by start date"),
    end_date: Optional[date] = Query(None, description="Filter by end date"),
    category: Optional[str] = Query(None, description="Filter by category"),
    type: Optional[RecordType] = Query(None, description="Filter by type (income/expense)"),
    min_amount: Optional[Decimal] = Query(None, description="Filter by minimum amount"),
    max_amount: Optional[Decimal] = Query(None, description="Filter by maximum amount"),
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records"),
    controller: FinancialRecordController = Depends(get_record_controller),
    current_user: dict = Depends(get_current_user)
):
    """
    Get financial records with filtering and pagination.
    
    Args:
        start_date: Filter by start date
        end_date: Filter by end date
        category: Filter by category
        type: Filter by type (income/expense)
        min_amount: Filter by minimum amount
        max_amount: Filter by maximum amount
        skip: Number of records to skip
        limit: Maximum number of records
        controller: Record controller instance
        current_user: Current authenticated user
        
    Returns:
        FinancialRecordListResponseSchema: List of records with total
    """
    filters = FinancialRecordFilterSchema(
        start_date=start_date,
        end_date=end_date,
        category=category,
        type=type,
        min_amount=min_amount,
        max_amount=max_amount,
        skip=skip,
        limit=limit
    )
    return controller.get_records(filters, current_user)


@router.get(
    "/categories",
    response_model=list[str],
    summary="Get all categories",
    description="Get a list of all unique categories."
)
def get_categories(
    controller: FinancialRecordController = Depends(get_record_controller),
    current_user: dict = Depends(get_current_user)
):
    """
    Get all unique categories.
    
    Args:
        controller: Record controller instance
        current_user: Current authenticated user
        
    Returns:
        list[str]: List of unique categories
    """
    return controller.get_categories(current_user)


@router.get(
    "/{record_id}",
    response_model=FinancialRecordResponseSchema,
    summary="Get record by ID",
    description="Get a specific financial record by ID."
)
def get_record(
    record_id: int,
    controller: FinancialRecordController = Depends(get_record_controller),
    current_user: dict = Depends(get_current_user)
):
    """
    Get financial record by ID.
    
    Args:
        record_id: Record ID
        controller: Record controller instance
        current_user: Current authenticated user
        
    Returns:
        FinancialRecordResponseSchema: Record details
    """
    return controller.get_record_by_id(record_id, current_user)


@router.put(
    "/{record_id}",
    response_model=FinancialRecordResponseSchema,
    summary="Update record",
    description="Update a financial record. Users can only update their own records."
)
def update_record(
    record_id: int,
    record_data: FinancialRecordUpdateSchema,
    controller: FinancialRecordController = Depends(get_record_controller),
    current_user: dict = Depends(require_analyst_or_higher)
):
    """
    Update a financial record.
    
    Args:
        record_id: Record ID
        record_data: Record update data
        controller: Record controller instance
        current_user: Current authenticated user
        
    Returns:
        FinancialRecordResponseSchema: Updated record
    """
    return controller.update_record(
        record_id,
        record_data,
        current_user
    )


@router.delete(
    "/{record_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete record",
    description="Delete a financial record. Admin can delete any records, analyst cannot."
)
def delete_record(
    record_id: int,
    controller: FinancialRecordController = Depends(get_record_controller),
    current_user: dict = Depends(require_admin)
):
    """
    Delete a financial record.
    
    Args:
        record_id: Record ID
        controller: Record controller instance
        current_user: Current authenticated user
    """
    controller.delete_record(record_id, current_user)
