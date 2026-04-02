from collections import defaultdict
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.financial_record import FinancialRecord, TransactionType
from app.schemas.dashboard import (
    DashboardSummary, CategorySummary, MonthlyTrend, RecentActivity
)


class DashboardService:

    @staticmethod
    def get_summary(db: Session) -> DashboardSummary:
        active_records = db.query(FinancialRecord).filter(
            FinancialRecord.is_deleted == False
        ).all()

        total_income = sum(r.amount for r in active_records if r.type == TransactionType.INCOME)
        total_expense = sum(r.amount for r in active_records if r.type == TransactionType.EXPENSE)
        net_balance = round(total_income - total_expense, 2)

        # ── Category breakdown ───────────────────────────────────────────────
        income_by_cat: dict = defaultdict(lambda: {"total": 0.0, "count": 0})
        expense_by_cat: dict = defaultdict(lambda: {"total": 0.0, "count": 0})

        for r in active_records:
            target = income_by_cat if r.type == TransactionType.INCOME else expense_by_cat
            target[r.category]["total"] += r.amount
            target[r.category]["count"] += 1

        income_by_category = [
            CategorySummary(category=cat, total=round(v["total"], 2), count=v["count"])
            for cat, v in sorted(income_by_cat.items(), key=lambda x: -x[1]["total"])
        ]
        expense_by_category = [
            CategorySummary(category=cat, total=round(v["total"], 2), count=v["count"])
            for cat, v in sorted(expense_by_cat.items(), key=lambda x: -x[1]["total"])
        ]

        # ── Monthly trends ───────────────────────────────────────────────────
        monthly: dict = defaultdict(lambda: {"income": 0.0, "expense": 0.0})
        for r in active_records:
            key = r.date.strftime("%Y-%m")
            if r.type == TransactionType.INCOME:
                monthly[key]["income"] += r.amount
            else:
                monthly[key]["expense"] += r.amount

        monthly_trends = [
            MonthlyTrend(
                month=month,
                income=round(v["income"], 2),
                expense=round(v["expense"], 2),
                net=round(v["income"] - v["expense"], 2),
            )
            for month, v in sorted(monthly.items())
        ]

        # ── Recent activity (last 10) ────────────────────────────────────────
        recent_records = (
            db.query(FinancialRecord)
            .filter(FinancialRecord.is_deleted == False)
            .order_by(FinancialRecord.created_at.desc())
            .limit(10)
            .all()
        )
        recent_activity = [
            RecentActivity(
                id=r.id,
                type=r.type,
                category=r.category,
                amount=r.amount,
                date=r.date.isoformat(),
                description=r.description,
            )
            for r in recent_records
        ]

        return DashboardSummary(
            total_income=round(total_income, 2),
            total_expense=round(total_expense, 2),
            net_balance=net_balance,
            total_records=len(active_records),
            income_by_category=income_by_category,
            expense_by_category=expense_by_category,
            monthly_trends=monthly_trends,
            recent_activity=recent_activity,
        )
