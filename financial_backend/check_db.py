import os
os.chdir('C:/Users/MYSEL/Downloads/financial_backend audit fix/financial_backend')

from sqlmodel import create_engine, Session, select
from app.modules.users.models import User
from app.modules.records.models import FinancialRecord
from app.core.config import get_settings

settings = get_settings()
print(f'Database URL: {settings.DATABASE_URL}')

engine = create_engine(settings.DATABASE_URL, echo=False)
with Session(engine) as session:
    users = session.exec(select(User)).all()
    print(f'\nUsers in database ({len(users)}):')
    for u in users:
        print(f'  - {u.email} ({u.role}) - Active: {u.is_active}')
    
    records = session.exec(select(FinancialRecord)).all()
    print(f'\nRecords in database ({len(records)}):')
    for r in records[:5]:
        print(f'  - {r.category}: ${r.amount} ({r.type}) by user {r.created_by}')
    if len(records) > 5:
        print(f'  ... and {len(records) - 5} more')
