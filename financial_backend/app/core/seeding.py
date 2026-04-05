"""
Database seeding module.

This module handles seeding of default users and dummy financial records
for testing and demonstration purposes.
"""

from datetime import date, timedelta
from decimal import Decimal
from sqlmodel import Session, select, func

from app.modules.users.service import UserService
from app.modules.users.models import UserRole
from app.modules.records.models import FinancialRecord, RecordType
from app.modules.records.service import FinancialRecordService
from app.modules.records.schemas import FinancialRecordCreateSchema


def seed_all_users(session: Session) -> dict:
    """
    Seed all three role users (admin, analyst, viewer) if they don't exist.
    
    Args:
        session: Database session
        
    Returns:
        dict: Dictionary with user roles as keys and user objects as values
    """
    user_service = UserService(session)
    
    users = {}
    
    # Seed admin
    admin = user_service.seed_admin_user(
        email="admin@example.com",
        password="admin123",
        name="Admin"
    )
    users['admin'] = admin
    
    # Seed analyst
    analyst = user_service.seed_analyst_user(
        email="analyst@example.com",
        password="analyst123",
        name="Analyst"
    )
    users['analyst'] = analyst
    
    # Seed viewer
    viewer = user_service.seed_viewer_user(
        email="viewer@example.com",
        password="viewer123",
        name="Viewer"
    )
    users['viewer'] = viewer
    
    return users


def seed_dummy_records(session: Session, users: dict) -> list:
    """
    Seed dummy financial records if none exist.
    
    Creates 6-10 records with a mix of income and expense types,
    multiple categories, different dates across 2-3 months,
    some created by analyst and some by admin.
    
    Args:
        session: Database session
        users: Dictionary of seeded users
        
    Returns:
        list: List of created records
    """
    # Check if any records already exist
    result = session.exec(select(func.count(FinancialRecord.id)))
    count = result.one()
    
    if count > 0:
        return []  # Records already exist, don't seed
    
    admin_id = users['admin'].id
    analyst_id = users['analyst'].id
    
    # Define dummy records
    today = date.today()
    
    dummy_records = [
        # Admin-created records
        {
            "amount": Decimal("5000.00"),
            "type": RecordType.INCOME,
            "category": "Salary",
            "date": today - timedelta(days=60),
            "notes": "Monthly salary - January",
            "created_by": admin_id
        },
        {
            "amount": Decimal("1200.00"),
            "type": RecordType.EXPENSE,
            "category": "Rent",
            "date": today - timedelta(days=58),
            "notes": "January rent payment",
            "created_by": admin_id
        },
        {
            "amount": Decimal("800.00"),
            "type": RecordType.EXPENSE,
            "category": "Food",
            "date": today - timedelta(days=55),
            "notes": "Grocery shopping",
            "created_by": admin_id
        },
        {
            "amount": Decimal("200.00"),
            "type": RecordType.EXPENSE,
            "category": "Utilities",
            "date": today - timedelta(days=50),
            "notes": "Electricity bill",
            "created_by": admin_id
        },
        # Analyst-created records
        {
            "amount": Decimal("1500.00"),
            "type": RecordType.INCOME,
            "category": "Freelance",
            "date": today - timedelta(days=45),
            "notes": "Web development project",
            "created_by": analyst_id
        },
        {
            "amount": Decimal("3000.00"),
            "type": RecordType.INCOME,
            "category": "Bonus",
            "date": today - timedelta(days=30),
            "notes": "Performance bonus",
            "created_by": analyst_id
        },
        {
            "amount": Decimal("450.00"),
            "type": RecordType.EXPENSE,
            "category": "Food",
            "date": today - timedelta(days=25),
            "notes": "Dining out",
            "created_by": analyst_id
        },
        {
            "amount": Decimal("150.00"),
            "type": RecordType.EXPENSE,
            "category": "Utilities",
            "date": today - timedelta(days=20),
            "notes": "Internet bill",
            "created_by": analyst_id
        },
        {
            "amount": Decimal("5000.00"),
            "type": RecordType.INCOME,
            "category": "Salary",
            "date": today - timedelta(days=15),
            "notes": "Monthly salary - February",
            "created_by": admin_id
        },
        {
            "amount": Decimal("250.00"),
            "type": RecordType.EXPENSE,
            "category": "Entertainment",
            "date": today - timedelta(days=5),
            "notes": "Movie and dinner",
            "created_by": analyst_id
        },
    ]
    
    created_records = []
    for record_data in dummy_records:
        record = FinancialRecord(
            amount=record_data["amount"],
            type=record_data["type"],
            category=record_data["category"],
            date=record_data["date"],
            notes=record_data["notes"],
            created_by=record_data["created_by"]
        )
        session.add(record)
        created_records.append(record)
    
    session.commit()
    
    # Refresh all records to get their IDs
    for record in created_records:
        session.refresh(record)
    
    return created_records


def run_all_seeding(session: Session) -> dict:
    """
    Run all database seeding operations.
    
    Args:
        session: Database session
        
    Returns:
        dict: Results of seeding operations
    """
    results = {
        "users": {},
        "records_count": 0
    }
    
    # Seed all three role users
    users = seed_all_users(session)
    results["users"] = {
        role: {"id": user.id, "email": user.email, "name": user.name}
        for role, user in users.items()
    }
    
    # Seed dummy records
    records = seed_dummy_records(session, users)
    results["records_count"] = len(records)
    
    return results
