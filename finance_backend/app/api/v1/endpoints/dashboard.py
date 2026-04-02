from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.dashboard import DashboardSummary
from app.services.dashboard_service import DashboardService
from app.middleware.auth import require_analyst_or_above
from app.models.user import User

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/summary", response_model=DashboardSummary)
def get_dashboard_summary(
    db: Session = Depends(get_db),
    _: User = Depends(require_analyst_or_above),
):
    """
    [ANALYST / ADMIN] Get full dashboard summary.

    Returns:
    - Total income, expenses, net balance
    - Category-wise breakdown for income and expenses
    - Monthly trends (last N months)
    - Recent 10 transactions
    """
    return DashboardService.get_summary(db)
