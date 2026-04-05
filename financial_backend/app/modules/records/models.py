from sqlmodel import SQLModel, Field
from sqlalchemy import Column, Numeric, Enum as SAEnum
from datetime import date as datetime_date, datetime
from decimal import Decimal
from typing import Optional, List
from enum import Enum


class RecordType(str, Enum):
    INCOME = "income"
    EXPENSE = "expense"


class FinancialRecord(SQLModel, table=True):
    __tablename__: str = "financial_records"  # FIXED

    id: Optional[int] = Field(default=None, primary_key=True)

    amount: Decimal = Field(
        sa_column=Column(Numeric(10, 2), nullable=False)
    )

    # Persist enum values ("income"/"expense"), not member names ("INCOME"/"EXPENSE")
    type: RecordType = Field(
        sa_column=Column(
            SAEnum(
                RecordType,
                values_callable=lambda obj: [m.value for m in obj],
                native_enum=False,
                length=32,
            ),
            nullable=False,
            index=True,
        )
    )
    category: str = Field(index=True)
    date: datetime_date = Field(index=True)
    notes: Optional[str] = None
    created_by: int = Field(foreign_key="users.id", index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)



class FinancialRecordBase(SQLModel):
    amount: Decimal
    type: RecordType
    category: str
    date: datetime_date
    notes: Optional[str] = None


class FinancialRecordCreate(FinancialRecordBase):
    pass


class FinancialRecordUpdate(SQLModel):
    amount: Optional[Decimal] = None
    type: Optional[RecordType] = None
    category: Optional[str] = None
    date: Optional[datetime_date] = None
    notes: Optional[str] = None


class FinancialRecordResponse(FinancialRecordBase):
    id: int
    created_by: int
    created_at: datetime

    class Config:
        from_attributes = True


class FinancialRecordListResponse(SQLModel):
    records: List[FinancialRecordResponse]
    total: int
