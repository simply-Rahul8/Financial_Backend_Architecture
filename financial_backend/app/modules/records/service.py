"""
Financial records service module.

This module provides business logic for financial record operations.
"""

from sqlmodel import Session, select, and_, func
from typing import List, Optional
from datetime import date
from decimal import Decimal
from app.modules.records.models import FinancialRecord, RecordType
from app.modules.records.schemas import (
    FinancialRecordCreateSchema,
    FinancialRecordUpdateSchema,
    FinancialRecordFilterSchema
)
from app.modules.users.models import UserRole
from app.core.exceptions import NotFoundException, ForbiddenException


def _analyst_owner_scope_user_id(current_user: dict) -> Optional[int]:
    """Analysts are restricted to their own records; others are not scoped here."""
    if current_user.get("role") == UserRole.ANALYST.value:
        return current_user.get("id")
    return None


class FinancialRecordService:
    """Service class for financial record operations."""
    
    def __init__(self, session: Session):
        """
        Initialize financial record service.
        
        Args:
            session: Database session
        """
        self.session = session
    
    def create_record(
        self,
        record_data: FinancialRecordCreateSchema,
        user_id: int
    ) -> FinancialRecord:
        """
        Create a new financial record.
        
        Args:
            record_data: Record creation data
            user_id: ID of user creating the record
            
        Returns:
            FinancialRecord: Created record
        """
        record = FinancialRecord(
            amount=record_data.amount,
            type=record_data.type,
            category=record_data.category,
            date=record_data.date,
            notes=record_data.notes,
            created_by=user_id
        )
        
        self.session.add(record)
        self.session.commit()
        self.session.refresh(record)
        
        return record
    
    def get_record_by_id(
        self,
        record_id: int,
        current_user: Optional[dict] = None
    ) -> Optional[FinancialRecord]:
        """
        Get financial record by ID with analyst ownership enforced in the service layer.
        """
        record = self.session.get(FinancialRecord, record_id)
        if record is None:
            return None
        if current_user is None:
            return record
        scope_uid = _analyst_owner_scope_user_id(current_user)
        if scope_uid is not None and record.created_by != scope_uid:
            raise ForbiddenException("You can only access your own records")
        return record
    
    def get_records(
        self,
        filters: FinancialRecordFilterSchema,
        current_user: dict
    ) -> tuple[List[FinancialRecord], int]:
        """
        Get financial records with filtering.
        
        Args:
            filters: Filter criteria
            current_user: Authenticated user (analysts only see their own rows)
            
        Returns:
            tuple: (list of records, total count)
        """
        scope_uid = _analyst_owner_scope_user_id(current_user)
        statement = select(FinancialRecord)
        conditions = []
        
        # Apply filters
        if filters.start_date:
            conditions.append(FinancialRecord.date >= filters.start_date)
        if filters.end_date:
            conditions.append(FinancialRecord.date <= filters.end_date)
        if filters.category:
            conditions.append(FinancialRecord.category == filters.category)
        if filters.type:
            conditions.append(FinancialRecord.type == filters.type)
        if filters.min_amount:
            conditions.append(FinancialRecord.amount >= filters.min_amount)
        if filters.max_amount:
            conditions.append(FinancialRecord.amount <= filters.max_amount)
        if scope_uid is not None:
            conditions.append(FinancialRecord.created_by == scope_uid)
        
        if conditions:
            statement = statement.where(and_(*conditions))
        
        count_stmt = select(func.count(FinancialRecord.id))
        if conditions:
            count_stmt = count_stmt.where(and_(*conditions))
        total = self.session.exec(count_stmt).one()
        
        statement = statement.order_by(FinancialRecord.date.desc())
        statement = statement.offset(filters.skip).limit(filters.limit)
        records = list(self.session.exec(statement).all())
        
        return records, total
    
    def update_record(
        self,
        record_id: int,
        record_data: FinancialRecordUpdateSchema,
        current_user: dict
    ) -> FinancialRecord:
        """
        Update a financial record.
        
        Args:
            record_id: Record ID
            record_data: Record update data
            current_user: Current authenticated user
            
        Returns:
            FinancialRecord: Updated record
            
        Raises:
            NotFoundException: If record not found
            ForbiddenException: If user is not authorized
        """
        record = self.get_record_by_id(record_id, current_user)
        if not record:
            raise NotFoundException(f"Record with ID {record_id} not found")
        
        # Update fields
        if record_data.amount is not None:
            record.amount = record_data.amount
        if record_data.type is not None:
            record.type = record_data.type
        if record_data.category is not None:
            record.category = record_data.category
        if record_data.date is not None:
            record.date = record_data.date
        if record_data.notes is not None:
            record.notes = record_data.notes
        
        self.session.add(record)
        self.session.commit()
        self.session.refresh(record)
        
        return record
    
    def delete_record(
        self,
        record_id: int,
        current_user: dict
    ) -> None:
        """
        Delete a financial record.
        
        Args:
            record_id: Record ID
            current_user: Current authenticated user
            
        Raises:
            NotFoundException: If record not found
            ForbiddenException: If user is not authorized
        """
        record = self.session.get(FinancialRecord, record_id)
        if not record:
            raise NotFoundException(f"Record with ID {record_id} not found")
        
        user_role = current_user.get("role")
        is_admin = user_role == UserRole.ADMIN.value
        
        # Admin can delete any record, others cannot delete
        if not is_admin:
            raise ForbiddenException("Only admins can delete records")
        
        self.session.delete(record)
        self.session.commit()
    
    def get_categories(self, current_user: dict) -> List[str]:
        """
        Get all unique categories (scoped for analysts).
        """
        statement = select(FinancialRecord.category).distinct()
        scope_uid = _analyst_owner_scope_user_id(current_user)
        if scope_uid is not None:
            statement = statement.where(FinancialRecord.created_by == scope_uid)
        results = self.session.exec(statement).all()
        return [cat for cat in results if cat]
    
    def get_total_by_type(
        self,
        record_type: RecordType,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> Decimal:
        """
        Get total amount for a specific record type.
        
        Args:
            record_type: Type of record (income/expense)
            start_date: Optional start date filter
            end_date: Optional end date filter
            
        Returns:
            Decimal: Total amount
        """
        statement = select(func.sum(FinancialRecord.amount)).where(
            FinancialRecord.type == record_type
        )
        
        if start_date:
            statement = statement.where(FinancialRecord.date >= start_date)
        if end_date:
            statement = statement.where(FinancialRecord.date <= end_date)
        
        result = self.session.exec(statement).first()
        return result or Decimal("0")
    
    def get_category_totals(
        self,
        record_type: Optional[RecordType] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> dict:
        """
        Get totals grouped by category.
        
        Args:
            record_type: Optional type filter
            start_date: Optional start date filter
            end_date: Optional end date filter
            
        Returns:
            dict: Category -> total amount mapping
        """
        statement = select(
            FinancialRecord.category,
            func.sum(FinancialRecord.amount)
        ).group_by(FinancialRecord.category)
        
        if record_type:
            statement = statement.where(FinancialRecord.type == record_type)
        if start_date:
            statement = statement.where(FinancialRecord.date >= start_date)
        if end_date:
            statement = statement.where(FinancialRecord.date <= end_date)
        
        results = self.session.exec(statement).all()
        return {category: float(total) for category, total in results}
