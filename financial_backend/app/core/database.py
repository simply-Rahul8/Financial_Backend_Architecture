"""
Database configuration module.

This module provides database engine, session management,
and initialization functions using SQLModel.
"""

from sqlmodel import SQLModel, create_engine, Session
from typing import Generator
from sqlalchemy import inspect, text
from app.core.config import get_settings

settings = get_settings()

# Create database engine
engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {}
)


def _sqlite_add_missing_financial_record_columns() -> None:
    """
    ``create_all`` does not ALTER existing SQLite tables. Older DB files may be missing
    columns that the current model expects. Add each missing column with a safe default
    so existing rows remain valid.
    """
    if engine.url.drivername != "sqlite":
        return
    insp = inspect(engine)
    if not insp.has_table("financial_records"):
        return
    col_names = {c["name"] for c in insp.get_columns("financial_records")}
    # Column name -> SQLite ADD COLUMN clause (must match FinancialRecord model)
    additions = [
        ("amount", "NUMERIC(10, 2) NOT NULL DEFAULT 0"),
        ("type", "VARCHAR(32) NOT NULL DEFAULT 'expense'"),
        ("category", "VARCHAR(50) NOT NULL DEFAULT ''"),
        ("date", "TEXT NOT NULL DEFAULT '2000-01-01'"),
        ("notes", "TEXT"),
        ("created_by", "INTEGER NOT NULL DEFAULT 1"),
        ("created_at", "TEXT DEFAULT (datetime('now'))"),
    ]
    with engine.begin() as conn:
        for col, ddl in additions:
            if col in col_names:
                continue
            conn.execute(text(f'ALTER TABLE financial_records ADD COLUMN "{col}" {ddl}'))


def init_db() -> None:
    """
    Initialize the database by creating all tables.
    
    This function should be called once at application startup.
    """
    SQLModel.metadata.create_all(engine)
    _sqlite_add_missing_financial_record_columns()


def get_session() -> Generator[Session, None, None]:
    """
    Get a database session.
    
    Yields:
        Session: SQLModel database session
        
    Usage:
        Use as a FastAPI dependency:
        ```python
        @app.get("/items")
        def read_items(session: Session = Depends(get_session)):
            ...
        ```
    """
    with Session(engine) as session:
        yield session
