"""
Financial records schemas module.

This module defines Pydantic schemas for financial record
request and response validation.
"""

from pydantic import BaseModel, Field
from datetime import date as datetime_date, datetime
from decimal import Decimal
from typing import Optional
from app.modules.records.models import RecordType


class FinancialRecordBaseSchema(BaseModel):
    """Base financial record schema."""
    
    amount: Decimal = Field(..., gt=0, description="Transaction amount (must be positive)")
    type: RecordType
    category: str = Field(..., min_length=1, max_length=50)
    date: datetime_date
    notes: Optional[str] = Field(None, max_length=500)


class FinancialRecordCreateSchema(FinancialRecordBaseSchema):
    """Schema for creating a financial record."""
    pass


class FinancialRecordUpdateSchema(BaseModel):
    """Schema for updating a financial record."""
    
    amount: Optional[Decimal] = Field(None, gt=0)
    type: Optional[RecordType] = None
    category: Optional[str] = Field(None, min_length=1, max_length=50)
    date: Optional[datetime_date] = None
    notes: Optional[str] = Field(None, max_length=500)


class FinancialRecordResponseSchema(BaseModel):
    """Schema for financial record response."""
    
    id: int
    amount: Decimal
    type: RecordType
    category: str
    date: datetime_date
    notes: Optional[str]
    created_by: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class FinancialRecordListResponseSchema(BaseModel):
    """Schema for list of financial records response."""
    
    records: list[FinancialRecordResponseSchema]
    total: int


class FinancialRecordFilterSchema(BaseModel):
    """Schema for filtering financial records."""
    
    start_date: Optional[datetime_date] = None
    end_date: Optional[datetime_date] = None
    category: Optional[str] = None
    type: Optional[RecordType] = None
    min_amount: Optional[Decimal] = None
    max_amount: Optional[Decimal] = None
    skip: int = Field(0, ge=0)
    limit: int = Field(100, ge=1, le=1000)
