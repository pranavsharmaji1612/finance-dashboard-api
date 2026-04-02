from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.core.config import settings
from app.api.v1.router import api_router
from app.db.session import Base, engine

# ── Create all DB tables on startup ───────────────────────────────────────────
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
## Finance Dashboard API

A role-based backend system for managing financial records and analytics.

### Roles & Permissions

| Endpoint               | Viewer | Analyst | Admin |
|------------------------|--------|---------|-------|
| View records           | ✅     | ✅      | ✅    |
| View dashboard summary | ❌     | ✅      | ✅    |
| Create / Edit records  | ❌     | ❌      | ✅    |
| Delete records         | ❌     | ❌      | ✅    |
| Manage users           | ❌     | ❌      | ✅    |

### Quick Start
1. Register via `POST /api/v1/auth/register`
2. Login via `POST /api/v1/auth/login` to get a Bearer token
3. Use the token in the `Authorize` button above
    """,
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── CORS ───────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Global exception handler ───────────────────────────────────────────────────
@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": "An unexpected error occurred. Please try again later."},
    )


# ── Routes ─────────────────────────────────────────────────────────────────────
app.include_router(api_router)


@app.get("/", tags=["Health"])
def root():
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok"}
