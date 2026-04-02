# Finance Dashboard API

A role-based backend system for managing financial records and analytics, built with **FastAPI**, **SQLAlchemy**, and **SQLite**.

---

## Table of Contents

- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Quick Start](#quick-start)
- [Authentication](#authentication)
- [Role & Permission Matrix](#role--permission-matrix)
- [API Reference](#api-reference)
- [Running Tests](#running-tests)
- [Deployment](#deployment)
- [Design Decisions & Assumptions](#design-decisions--assumptions)

---

## Tech Stack

| Layer        | Technology                          |
|--------------|-------------------------------------|
| Framework    | FastAPI 0.115                        |
| ORM          | SQLAlchemy 2.0                       |
| Database     | SQLite (file-based, zero setup)      |
| Auth         | JWT via `python-jose`, bcrypt hashing |
| Validation   | Pydantic v2                          |
| Testing      | pytest + httpx (TestClient)          |
| Docs         | Auto-generated Swagger at `/docs`    |

---

## Project Structure

```
finance_backend/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── endpoints/
│   │       │   ├── auth.py        # Register, login, /me
│   │       │   ├── users.py       # User management (admin only)
│   │       │   ├── records.py     # Financial records CRUD
│   │       │   └── dashboard.py   # Summary & analytics
│   │       └── router.py          # Combines all routers
│   ├── core/
│   │   ├── config.py              # App settings (env-based)
│   │   └── security.py            # JWT + password hashing
│   ├── db/
│   │   └── session.py             # DB engine, session, Base
│   ├── middleware/
│   │   └── auth.py                # JWT extraction + role guards
│   ├── models/
│   │   ├── user.py                # User ORM model
│   │   └── financial_record.py    # FinancialRecord ORM model
│   ├── schemas/
│   │   ├── user.py                # Pydantic schemas for users
│   │   ├── financial_record.py    # Pydantic schemas for records
│   │   └── dashboard.py           # Pydantic schemas for summary
│   ├── services/
│   │   ├── user_service.py        # User business logic
│   │   ├── record_service.py      # Record business logic
│   │   └── dashboard_service.py   # Aggregation & analytics
│   └── main.py                    # App entry point
├── tests/
│   └── test_api.py                # 14 integration tests
├── seed.py                        # Seed DB with sample data
├── requirements.txt
├── render.yaml                    # One-click Render deploy
└── .env.example
```

---

## Quick Start

### 1. Clone & install

```bash
git clone <your-repo-url>
cd finance_backend

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

### 2. Set up environment

```bash
cp .env.example .env
# Edit .env and change SECRET_KEY to a long random string
```

### 3. Seed the database

```bash
python seed.py
```

This creates 3 users and 20 sample financial records:

| Role     | Email                   | Password    |
|----------|-------------------------|-------------|
| Admin    | admin@finance.com       | admin123    |
| Analyst  | analyst@finance.com     | analyst123  |
| Viewer   | viewer@finance.com      | viewer123   |

### 4. Run the server

```bash
uvicorn app.main:app --reload
```

Visit **http://localhost:8000/docs** for the interactive Swagger UI.

---

## Authentication

This API uses **JWT Bearer tokens**.

### Flow

```
POST /api/v1/auth/register   →  Create account (default role: viewer)
POST /api/v1/auth/login      →  Returns { access_token, user }
GET  /api/v1/auth/me         →  Returns current user info
```

### Using the token

Add to your request headers:
```
Authorization: Bearer <your_token>
```

In Swagger UI, click **Authorize** (top right) and paste your token.

---

## Role & Permission Matrix

| Action                     | Viewer | Analyst | Admin |
|----------------------------|:------:|:-------:|:-----:|
| Login / Register           | ✅     | ✅      | ✅    |
| View own profile           | ✅     | ✅      | ✅    |
| List financial records     | ✅     | ✅      | ✅    |
| Filter / search records    | ✅     | ✅      | ✅    |
| View dashboard summary     | ❌     | ✅      | ✅    |
| View monthly trends        | ❌     | ✅      | ✅    |
| Create financial records   | ❌     | ❌      | ✅    |
| Update financial records   | ❌     | ❌      | ✅    |
| Delete financial records   | ❌     | ❌      | ✅    |
| List all users             | ❌     | ❌      | ✅    |
| Create / update users      | ❌     | ❌      | ✅    |
| Delete users               | ❌     | ❌      | ✅    |

---

## API Reference

### Auth

| Method | Endpoint                  | Description              | Auth Required |
|--------|---------------------------|--------------------------|---------------|
| POST   | `/api/v1/auth/register`   | Register new user        | No            |
| POST   | `/api/v1/auth/login`      | Login, get JWT token     | No            |
| GET    | `/api/v1/auth/me`         | Get current user profile | Yes           |

### Users (Admin only)

| Method | Endpoint               | Description                  |
|--------|------------------------|------------------------------|
| GET    | `/api/v1/users/`       | List all users               |
| POST   | `/api/v1/users/`       | Create user with any role    |
| GET    | `/api/v1/users/{id}`   | Get user by ID               |
| PATCH  | `/api/v1/users/{id}`   | Update role or active status |
| DELETE | `/api/v1/users/{id}`   | Delete user permanently      |

### Financial Records

| Method | Endpoint                 | Description                           | Min Role |
|--------|--------------------------|---------------------------------------|----------|
| GET    | `/api/v1/records/`       | List records (paginated + filterable) | Viewer   |
| GET    | `/api/v1/records/{id}`   | Get single record                     | Viewer   |
| POST   | `/api/v1/records/`       | Create new record                     | Admin    |
| PATCH  | `/api/v1/records/{id}`   | Update record                         | Admin    |
| DELETE | `/api/v1/records/{id}`   | Soft-delete record                    | Admin    |

#### Record list filters (query params)

```
?type=income|expense
?category=salary|rent|food|...
?date_from=2024-01-01
?date_to=2024-03-31
?min_amount=1000
?max_amount=50000
?page=1&page_size=20
```

#### Available categories

`salary`, `freelance`, `investment`, `food`, `transport`, `utilities`,
`entertainment`, `healthcare`, `education`, `shopping`, `rent`, `other`

### Dashboard (Analyst + Admin)

| Method | Endpoint                       | Description                          |
|--------|--------------------------------|--------------------------------------|
| GET    | `/api/v1/dashboard/summary`    | Full dashboard analytics             |

#### Dashboard response includes

- `total_income`, `total_expense`, `net_balance`
- `income_by_category` — ranked by amount
- `expense_by_category` — ranked by amount
- `monthly_trends` — month-by-month income/expense/net
- `recent_activity` — last 10 transactions

---

## Running Tests

```bash
pytest tests/ -v
```

**14 tests** covering:

- Auth: register, duplicate email, login, wrong password, /me
- Records: role-based create/view/delete, filters, validation
- Dashboard: role access enforcement, unauthenticated access

---

## Deployment

### Deploy on Render (Free tier)

1. Push your code to a GitHub repo
2. Go to [render.com](https://render.com) → New Web Service
3. Connect your repo — Render auto-detects `render.yaml`
4. Set `SECRET_KEY` as a secret environment variable
5. Click **Deploy**

Your API will be live at `https://your-app.onrender.com/docs`

### Environment Variables

| Variable                       | Default                        | Notes                           |
|--------------------------------|--------------------------------|---------------------------------|
| `SECRET_KEY`                   | *(change this!)*               | Used for JWT signing            |
| `DATABASE_URL`                 | `sqlite:///./finance.db`       | Swap for PostgreSQL in prod     |
| `ACCESS_TOKEN_EXPIRE_MINUTES`  | `1440` (24 hours)              | Token lifetime                  |
| `DEBUG`                        | `true`                         | Set to `false` in production    |

---

## Design Decisions & Assumptions

### Why FastAPI?
FastAPI auto-generates Swagger docs from code, has first-class Pydantic integration, and async-ready architecture — ideal for a dashboard API that evaluators can interact with instantly via `/docs`.

### Why SQLite?
Zero configuration, single-file database, perfect for assignment submission. Switching to PostgreSQL requires only changing `DATABASE_URL` — no code changes needed.

### Soft Delete
Financial records use `is_deleted = True` instead of physical deletion. This preserves data integrity (audit trail), which is critical in any real finance system.

### Role Guards via FastAPI Dependencies
Access control is implemented as FastAPI dependency functions (`require_admin`, `require_analyst_or_above`). This keeps route handlers clean and makes permissions explicit and composable.

### Pagination
Record listing is paginated (default: 20 per page, max: 100). This is essential for any real dashboard that may have thousands of records.

### Assumptions Made
- A **Viewer** can see all records (not just their own). In a multi-tenant system, you'd add `owner_id` filtering.
- Soft-deleted records are excluded from all queries and dashboard summaries.
- Passwords are hashed with bcrypt — plaintext passwords are never stored.
- The seed script is idempotent — running it twice won't duplicate data.
