"""
Seed script: Run once to populate the database with:
  - 1 Admin user
  - 1 Analyst user
  - 1 Viewer user
  - 20 sample financial records
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import date, timedelta
import random
from app.db.session import SessionLocal, Base, engine
from app.models.user import User, UserRole
from app.models.financial_record import FinancialRecord, TransactionType, Category
from app.core.security import hash_password

Base.metadata.create_all(bind=engine)

SAMPLE_USERS = [
    {"full_name": "Admin User", "email": "admin@finance.com", "password": "admin123", "role": UserRole.ADMIN},
    {"full_name": "Analyst User", "email": "analyst@finance.com", "password": "analyst123", "role": UserRole.ANALYST},
    {"full_name": "Viewer User", "email": "viewer@finance.com", "password": "viewer123", "role": UserRole.VIEWER},
]

SAMPLE_RECORDS = [
    {"amount": 85000.00, "type": TransactionType.INCOME, "category": Category.SALARY, "description": "Monthly salary - March"},
    {"amount": 15000.00, "type": TransactionType.INCOME, "category": Category.FREELANCE, "description": "React dashboard project"},
    {"amount": 5000.00,  "type": TransactionType.INCOME, "category": Category.INVESTMENT, "description": "Mutual fund returns"},
    {"amount": 12000.00, "type": TransactionType.EXPENSE, "category": Category.RENT, "description": "Monthly rent"},
    {"amount": 3500.00,  "type": TransactionType.EXPENSE, "category": Category.FOOD, "description": "Groceries + dining"},
    {"amount": 1200.00,  "type": TransactionType.EXPENSE, "category": Category.TRANSPORT, "description": "Fuel + Uber"},
    {"amount": 800.00,   "type": TransactionType.EXPENSE, "category": Category.UTILITIES, "description": "Electricity + internet"},
    {"amount": 2500.00,  "type": TransactionType.EXPENSE, "category": Category.ENTERTAINMENT, "description": "Netflix, movies, weekend"},
    {"amount": 4500.00,  "type": TransactionType.EXPENSE, "category": Category.HEALTHCARE, "description": "Annual health checkup"},
    {"amount": 6000.00,  "type": TransactionType.EXPENSE, "category": Category.EDUCATION, "description": "Online courses"},
    {"amount": 85000.00, "type": TransactionType.INCOME, "category": Category.SALARY, "description": "Monthly salary - February"},
    {"amount": 8000.00,  "type": TransactionType.INCOME, "category": Category.FREELANCE, "description": "Logo design project"},
    {"amount": 12000.00, "type": TransactionType.EXPENSE, "category": Category.RENT, "description": "Monthly rent - Feb"},
    {"amount": 9500.00,  "type": TransactionType.EXPENSE, "category": Category.SHOPPING, "description": "Clothes + electronics"},
    {"amount": 3200.00,  "type": TransactionType.EXPENSE, "category": Category.FOOD, "description": "Groceries Feb"},
    {"amount": 2200.00,  "type": TransactionType.INCOME, "category": Category.INVESTMENT, "description": "Dividend received"},
    {"amount": 700.00,   "type": TransactionType.EXPENSE, "category": Category.UTILITIES, "description": "Water + gas bill"},
    {"amount": 1500.00,  "type": TransactionType.EXPENSE, "category": Category.ENTERTAINMENT, "description": "Concert tickets"},
    {"amount": 85000.00, "type": TransactionType.INCOME, "category": Category.SALARY, "description": "Monthly salary - January"},
    {"amount": 11000.00, "type": TransactionType.EXPENSE, "category": Category.RENT, "description": "Monthly rent - Jan"},
]


def seed():
    db = SessionLocal()
    try:
        # Check if already seeded
        if db.query(User).count() > 0:
            print("⚠️  Database already has data. Skipping seed.")
            return

        # Create users
        created_users = []
        for u in SAMPLE_USERS:
            user = User(
                full_name=u["full_name"],
                email=u["email"],
                hashed_password=hash_password(u["password"]),
                role=u["role"],
            )
            db.add(user)
            created_users.append(user)

        db.flush()  # get IDs without committing

        admin_id = created_users[0].id

        # Create financial records over the past 3 months
        today = date.today()
        for i, r in enumerate(SAMPLE_RECORDS):
            days_back = random.randint(0, 89)
            record = FinancialRecord(
                amount=r["amount"],
                type=r["type"],
                category=r["category"],
                date=today - timedelta(days=days_back),
                description=r["description"],
                created_by=admin_id,
            )
            db.add(record)

        db.commit()
        print("✅ Database seeded successfully!")
        print("\n📋 Login credentials:")
        for u in SAMPLE_USERS:
            print(f"   {u['role'].upper():10} → email: {u['email']}  password: {u['password']}")

    except Exception as e:
        db.rollback()
        print(f"❌ Seeding failed: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
