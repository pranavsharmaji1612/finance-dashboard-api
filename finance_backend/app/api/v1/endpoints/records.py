from datetime import date
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.financial_record import (
    RecordCreate, RecordOut, RecordUpdate, PaginatedRecords
)
from app.services.record_service import RecordService
from app.middleware.auth import get_active_user, require_admin
from app.models.financial_record import TransactionType, Category
from app.models.user import User

router = APIRouter(prefix="/records", tags=["Financial Records"])


@router.get("/", response_model=PaginatedRecords)
def list_records(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    type: Optional[TransactionType] = Query(None, description="Filter by type"),
    category: Optional[Category] = Query(None, description="Filter by category"),
    date_from: Optional[date] = Query(None, description="Filter from date (YYYY-MM-DD)"),
    date_to: Optional[date] = Query(None, description="Filter to date (YYYY-MM-DD)"),
    min_amount: Optional[float] = Query(None, ge=0, description="Minimum amount"),
    max_amount: Optional[float] = Query(None, ge=0, description="Maximum amount"),
    db: Session = Depends(get_db),
    _: User = Depends(get_active_user),  # all active users can view records
):
    """
    List financial records with optional filters and pagination.
    - **Viewer, Analyst, Admin**: All can view records.
    """
    return RecordService.get_records(
        db, page, page_size, type, category, date_from, date_to, min_amount, max_amount
    )


@router.get("/{record_id}", response_model=RecordOut)
def get_record(
    record_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_active_user),
):
    """Get a single financial record by ID."""
    return RecordService.get_record_by_id(db, record_id)


@router.post("/", response_model=RecordOut, status_code=201)
def create_record(
    data: RecordCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """
    [ADMIN] Create a new financial record.
    - Only admins can create records.
    """
    return RecordService.create_record(db, data, current_user.id)


@router.patch("/{record_id}", response_model=RecordOut)
def update_record(
    record_id: int,
    data: RecordUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    """[ADMIN] Update a financial record."""
    return RecordService.update_record(db, record_id, data)


@router.delete("/{record_id}")
def delete_record(
    record_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    """[ADMIN] Soft-delete a financial record."""
    return RecordService.delete_record(db, record_id)
