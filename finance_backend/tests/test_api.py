"""
Integration tests for Finance Dashboard API.
Run with: pytest tests/ -v
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.db.session import Base, get_db
from app.core.security import hash_password
from app.models.user import User, UserRole
from app.models.financial_record import FinancialRecord, TransactionType, Category
from datetime import date

# ── Test DB (in-memory SQLite) ─────────────────────────────────────────────────
TEST_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

Base.metadata.create_all(bind=engine)

client = TestClient(app)


# ── Fixtures ───────────────────────────────────────────────────────────────────

@pytest.fixture(autouse=True)
def reset_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


def create_user_in_db(role: UserRole, email: str = None) -> User:
    db = TestingSession()
    email = email or f"{role.value}@test.com"
    user = User(
        full_name=f"Test {role.value.title()}",
        email=email,
        hashed_password=hash_password("password123"),
        role=role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    db.close()
    return user


def get_token(email: str, password: str = "password123") -> str:
    resp = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    return resp.json()["access_token"]


def auth_header(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


# ── Auth Tests ─────────────────────────────────────────────────────────────────

class TestAuth:
    def test_register_success(self):
        resp = client.post("/api/v1/auth/register", json={
            "full_name": "New User", "email": "new@test.com", "password": "pass123"
        })
        assert resp.status_code == 201
        assert resp.json()["email"] == "new@test.com"
        assert resp.json()["role"] == "viewer"

    def test_register_duplicate_email(self):
        create_user_in_db(UserRole.VIEWER, "dup@test.com")
        resp = client.post("/api/v1/auth/register", json={
            "full_name": "Dup", "email": "dup@test.com", "password": "pass123"
        })
        assert resp.status_code == 409

    def test_login_success(self):
        create_user_in_db(UserRole.VIEWER, "login@test.com")
        resp = client.post("/api/v1/auth/login", json={"email": "login@test.com", "password": "password123"})
        assert resp.status_code == 200
        assert "access_token" in resp.json()

    def test_login_wrong_password(self):
        create_user_in_db(UserRole.VIEWER, "wrong@test.com")
        resp = client.post("/api/v1/auth/login", json={"email": "wrong@test.com", "password": "wrongpass"})
        assert resp.status_code == 401

    def test_me_returns_current_user(self):
        create_user_in_db(UserRole.VIEWER, "me@test.com")
        token = get_token("me@test.com")
        resp = client.get("/api/v1/auth/me", headers=auth_header(token))
        assert resp.status_code == 200
        assert resp.json()["email"] == "me@test.com"


# ── Record Tests ───────────────────────────────────────────────────────────────

class TestRecords:
    def _seed_record(self, user_id: int) -> FinancialRecord:
        db = TestingSession()
        record = FinancialRecord(
            amount=1000.0, type=TransactionType.INCOME,
            category=Category.SALARY, date=date.today(),
            created_by=user_id,
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        db.close()
        return record

    def test_viewer_can_list_records(self):
        create_user_in_db(UserRole.VIEWER, "v@test.com")
        token = get_token("v@test.com")
        resp = client.get("/api/v1/records/", headers=auth_header(token))
        assert resp.status_code == 200

    def test_viewer_cannot_create_record(self):
        create_user_in_db(UserRole.VIEWER, "v2@test.com")
        token = get_token("v2@test.com")
        resp = client.post("/api/v1/records/", headers=auth_header(token), json={
            "amount": 500, "type": "income", "category": "salary", "date": str(date.today())
        })
        assert resp.status_code == 403

    def test_admin_can_create_record(self):
        create_user_in_db(UserRole.ADMIN, "admin@test.com")
        token = get_token("admin@test.com")
        resp = client.post("/api/v1/records/", headers=auth_header(token), json={
            "amount": 5000, "type": "income", "category": "salary",
            "date": str(date.today()), "description": "Test record"
        })
        assert resp.status_code == 201
        assert resp.json()["amount"] == 5000.0

    def test_admin_can_delete_record(self):
        admin = create_user_in_db(UserRole.ADMIN, "del@test.com")
        record = self._seed_record(admin.id)
        token = get_token("del@test.com")
        resp = client.delete(f"/api/v1/records/{record.id}", headers=auth_header(token))
        assert resp.status_code == 200

    def test_filter_by_type(self):
        admin = create_user_in_db(UserRole.ADMIN, "filter@test.com")
        self._seed_record(admin.id)
        token = get_token("filter@test.com")
        resp = client.get("/api/v1/records/?type=income", headers=auth_header(token))
        assert resp.status_code == 200
        for r in resp.json()["results"]:
            assert r["type"] == "income"

    def test_invalid_amount_rejected(self):
        create_user_in_db(UserRole.ADMIN, "val@test.com")
        token = get_token("val@test.com")
        resp = client.post("/api/v1/records/", headers=auth_header(token), json={
            "amount": -100, "type": "income", "category": "salary", "date": str(date.today())
        })
        assert resp.status_code == 422


# ── Dashboard Tests ────────────────────────────────────────────────────────────

class TestDashboard:
    def test_analyst_can_access_dashboard(self):
        create_user_in_db(UserRole.ANALYST, "an@test.com")
        token = get_token("an@test.com")
        resp = client.get("/api/v1/dashboard/summary", headers=auth_header(token))
        assert resp.status_code == 200
        data = resp.json()
        assert "total_income" in data
        assert "total_expense" in data
        assert "net_balance" in data

    def test_viewer_cannot_access_dashboard(self):
        create_user_in_db(UserRole.VIEWER, "vd@test.com")
        token = get_token("vd@test.com")
        resp = client.get("/api/v1/dashboard/summary", headers=auth_header(token))
        assert resp.status_code == 403

    def test_unauthenticated_cannot_access_dashboard(self):
        resp = client.get("/api/v1/dashboard/summary")
        assert resp.status_code == 401
