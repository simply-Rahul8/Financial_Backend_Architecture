"""
Financial records controller module.

This module provides controller functions for financial record endpoints.
"""

from sqlmodel import Session
from typing import List
from app.modules.records.service import FinancialRecordService
from app.modules.records.schemas import (
    FinancialRecordCreateSchema,
    FinancialRecordUpdateSchema,
    FinancialRecordResponseSchema,
    FinancialRecordListResponseSchema,
    FinancialRecordFilterSchema
)
class FinancialRecordController:
    """Controller class for financial record operations."""
    
    def __init__(self, session: Session):
        """
        Initialize financial record controller.
        
        Args:
            session: Database session
        """
        self.service = FinancialRecordService(session)
    
    def create_record(
        self,
        record_data: FinancialRecordCreateSchema,
        user_id: int
    ) -> FinancialRecordResponseSchema:
        """
        Create a new financial record.
        
        Args:
            record_data: Record creation data
            user_id: ID of user creating the record
            
        Returns:
            FinancialRecordResponseSchema: Created record response
        """
        record = self.service.create_record(record_data, user_id)
        return FinancialRecordResponseSchema.model_validate(record)
    
    def get_record_by_id(
        self,
        record_id: int,
        current_user: dict
    ) -> FinancialRecordResponseSchema:
        """
        Get financial record by ID.
        
        Args:
            record_id: Record ID
            current_user: Current authenticated user
            
        Returns:
            FinancialRecordResponseSchema: Record response
            
        Raises:
            NotFoundException: If record not found
        """
        from app.core.exceptions import NotFoundException
        record = self.service.get_record_by_id(record_id, current_user)
        if not record:
            raise NotFoundException(f"Record with ID {record_id} not found")
        return FinancialRecordResponseSchema.model_validate(record)
    
    def get_records(
        self,
        filters: FinancialRecordFilterSchema,
        current_user: dict
    ) -> FinancialRecordListResponseSchema:
        """
        Get financial records with filtering.
        
        Args:
            filters: Filter criteria
            current_user: Current authenticated user
            
        Returns:
            FinancialRecordListResponseSchema: List of records with total
        """
        records, total = self.service.get_records(filters, current_user)
        return FinancialRecordListResponseSchema(
            records=[FinancialRecordResponseSchema.model_validate(r) for r in records],
            total=total
        )
    
    def update_record(
        self,
        record_id: int,
        record_data: FinancialRecordUpdateSchema,
        current_user: dict
    ) -> FinancialRecordResponseSchema:
        """
        Update a financial record.
        
        Args:
            record_id: Record ID
            record_data: Record update data
            current_user: Current authenticated user dict
            
        Returns:
            FinancialRecordResponseSchema: Updated record response
        """
        record = self.service.update_record(record_id, record_data, current_user)
        return FinancialRecordResponseSchema.model_validate(record)
    
    def delete_record(
        self,
        record_id: int,
        current_user: dict
    ) -> None:
        """
        Delete a financial record.
        
        Args:
            record_id: Record ID
            current_user: Current authenticated user dict
        """
        self.service.delete_record(record_id, current_user)
    
    def get_categories(self, current_user: dict) -> List[str]:
        """
        Get all unique categories.
        
        Returns:
            List[str]: List of unique categories
        """
        return self.service.get_categories(current_user)
