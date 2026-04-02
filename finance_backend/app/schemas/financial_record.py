from datetime import date, datetime
from typing import Annotated, Optional
from pydantic import BaseModel, Field, field_validator
from app.models.financial_record import TransactionType, Category


# ── Input Schemas ──────────────────────────────────────────────────────────────

class RecordCreate(BaseModel):
    amount: Annotated[float, Field(gt=0, description="Must be a positive number")]
    transaction_type: TransactionType = Field(..., alias="type")
    category: Category
    record_date: date = Field(default_factory=date.today, alias="date")
    description: Optional[str] = Field(None, max_length=500)

    model_config = {"populate_by_name": True}

    @field_validator("amount")
    @classmethod
    def round_amount(cls, v: float) -> float:
        return round(v, 2)


class RecordUpdate(BaseModel):
    amount: Optional[Annotated[float, Field(gt=0)]] = None
    transaction_type: Optional[TransactionType] = Field(None, alias="type")
    category: Optional[Category] = None
    record_date: Optional[date] = Field(None, alias="date")
    description: Optional[str] = Field(None, max_length=500)

    model_config = {"populate_by_name": True}

    @field_validator("amount")
    @classmethod
    def round_amount(cls, v: Optional[float]) -> Optional[float]:
        return round(v, 2) if v is not None else None


# ── Output Schema ──────────────────────────────────────────────────────────────

class RecordOut(BaseModel):
    id: int
    amount: float
    type: TransactionType
    category: Category
    date: date
    description: Optional[str]
    created_by: int
    created_at: datetime
    updated_at: Optional[datetime]

    model_config = {"from_attributes": True}


class PaginatedRecords(BaseModel):
    total: int
    page: int
    page_size: int
    results: list[RecordOut]


class PaginatedRecords(BaseModel):
    total: int
    page: int
    page_size: int
    results: list[RecordOut]
