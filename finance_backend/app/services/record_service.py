from datetime import date
from typing import Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.financial_record import FinancialRecord, TransactionType, Category
from app.schemas.financial_record import RecordCreate, RecordUpdate, PaginatedRecords, RecordOut


class RecordService:

    @staticmethod
    def create_record(db: Session, data: RecordCreate, user_id: int) -> FinancialRecord:
        record = FinancialRecord(
            amount=data.amount,
            type=data.transaction_type,
            category=data.category,
            date=data.record_date,
            description=data.description,
            created_by=user_id,
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        return record

    @staticmethod
    def get_records(
        db: Session,
        page: int = 1,
        page_size: int = 20,
        type: Optional[TransactionType] = None,
        category: Optional[Category] = None,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None,
        min_amount: Optional[float] = None,
        max_amount: Optional[float] = None,
    ) -> PaginatedRecords:
        query = db.query(FinancialRecord).filter(FinancialRecord.is_deleted == False)

        if type:
            query = query.filter(FinancialRecord.type == type)
        if category:
            query = query.filter(FinancialRecord.category == category)
        if date_from:
            query = query.filter(FinancialRecord.date >= date_from)
        if date_to:
            query = query.filter(FinancialRecord.date <= date_to)
        if min_amount is not None:
            query = query.filter(FinancialRecord.amount >= min_amount)
        if max_amount is not None:
            query = query.filter(FinancialRecord.amount <= max_amount)

        total = query.count()
        records = (
            query.order_by(FinancialRecord.date.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )

        return PaginatedRecords(
            total=total,
            page=page,
            page_size=page_size,
            results=[RecordOut.model_validate(r) for r in records],
        )

    @staticmethod
    def get_record_by_id(db: Session, record_id: int) -> FinancialRecord:
        record = (
            db.query(FinancialRecord)
            .filter(FinancialRecord.id == record_id, FinancialRecord.is_deleted == False)
            .first()
        )
        if not record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Record with id {record_id} not found.",
            )
        return record

    @staticmethod
    def update_record(db: Session, record_id: int, data: RecordUpdate) -> FinancialRecord:
        record = RecordService.get_record_by_id(db, record_id)
        update_data = data.model_dump(exclude_none=True, by_alias=False)
        # Map schema field names back to model field names
        field_map = {"transaction_type": "type", "record_date": "date"}
        for field, value in update_data.items():
            model_field = field_map.get(field, field)
            setattr(record, model_field, value)
        db.commit()
        db.refresh(record)
        return record

    @staticmethod
    def delete_record(db: Session, record_id: int) -> dict:
        record = RecordService.get_record_by_id(db, record_id)
        record.is_deleted = True  # soft delete
        db.commit()
        return {"message": f"Record {record_id} deleted successfully."}
