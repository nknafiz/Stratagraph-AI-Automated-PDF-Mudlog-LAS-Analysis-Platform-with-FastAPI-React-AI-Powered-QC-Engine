from fastapi import APIRouter, Depends, Query
from sqlmodel.ext.asyncio.session import AsyncSession
from typing import Annotated
from src.core.database import get_db
from src.core.dependencies import require_supervisor
from src.analytics.schemas import AnalyticsSummary, ScoreTrend, FailRateByCheck
from src.analytics.crud import get_summary_stats, get_score_trends, get_fail_rate_by_check
from src.auth.models import User

router = APIRouter(prefix="/api/v1/analytics", tags=["analytics"])

@router.get("/summary", response_model=AnalyticsSummary)
async def get_analytics_summary(
    current_user: Annotated[User, Depends(require_supervisor)],
    session: Annotated[AsyncSession, Depends(get_db)]
):
    """Get overall analytics summary (supervisor only)."""
    stats = await get_summary_stats(session)
    return AnalyticsSummary(**stats)

@router.get("/trends", response_model=list[ScoreTrend])
async def get_score_trends_endpoint(
    current_user: Annotated[User, Depends(require_supervisor)],
    session: Annotated[AsyncSession, Depends(get_db)],
    days: int = Query(30, ge=1, le=365, description="Number of days to look back"),
):
    """Get score trends over time (supervisor only)."""
    trends = await get_score_trends(session, days)
    return [ScoreTrend(**t) for t in trends]

@router.get("/checks", response_model=list[FailRateByCheck])
async def get_fail_rates_by_check(
    current_user: Annotated[User, Depends(require_supervisor)],
    session: Annotated[AsyncSession, Depends(get_db)],
    days: int = Query(30, ge=1, le=365, description="Number of days to look back"),
):
    """Get fail rate by check type (supervisor only)."""
    fail_rates = await get_fail_rate_by_check(session, days)
    return [FailRateByCheck(**f) for f in fail_rates]