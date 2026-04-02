from typing import List
from pydantic import BaseModel


class CategorySummary(BaseModel):
    category: str
    total: float
    count: int


class MonthlyTrend(BaseModel):
    month: str          # e.g. "2024-03"
    income: float
    expense: float
    net: float


class RecentActivity(BaseModel):
    id: int
    type: str
    category: str
    amount: float
    date: str
    description: str | None


class DashboardSummary(BaseModel):
    total_income: float
    total_expense: float
    net_balance: float
    total_records: int
    income_by_category: List[CategorySummary]
    expense_by_category: List[CategorySummary]
    monthly_trends: List[MonthlyTrend]
    recent_activity: List[RecentActivity]
