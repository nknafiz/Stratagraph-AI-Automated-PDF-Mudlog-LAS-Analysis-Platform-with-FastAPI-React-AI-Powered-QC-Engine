from sqlmodel import Session, select, func
from sqlalchemy import case
from typing import List, Optional
from datetime import datetime, timedelta
from src.reports.models import QCReportRecord, QCCheck, Verdict, CheckResult, CheckSeverity


async def get_summary_stats(session: Session) -> dict:
    """Get overall analytics summary."""
    total_reports_stmt = select(func.count(QCReportRecord.id))
    total_reports_result = await session.exec(total_reports_stmt)
    total_reports = total_reports_result.one()
    
    avg_score_stmt = select(func.avg(QCReportRecord.score)).where(QCReportRecord.score.isnot(None))
    avg_score_result = await session.exec(avg_score_stmt)
    avg_score = avg_score_result.one() or 0.0
    
    pass_count_stmt = select(func.count(QCReportRecord.id)).where(QCReportRecord.verdict == Verdict.PASS)
    pass_count_result = await session.exec(pass_count_stmt)
    pass_count = pass_count_result.one() or 0
    
    fail_count_stmt = select(func.count(QCReportRecord.id)).where(QCReportRecord.verdict == Verdict.FAIL)
    fail_count_result = await session.exec(fail_count_stmt)
    fail_count = fail_count_result.one() or 0
    
    review_count_stmt = select(func.count(QCReportRecord.id)).where(QCReportRecord.verdict == Verdict.REVIEW)
    review_count_result = await session.exec(review_count_stmt)
    review_count = review_count_result.one() or 0
    
    total_checks_stmt = select(func.count(QCCheck.id))
    total_checks_result = await session.exec(total_checks_stmt)
    total_checks = total_checks_result.one() or 0
    
    return {
        "total_reports": total_reports,
        "avg_score": round(avg_score, 2) if avg_score else 0.0,
        "pass_rate": round((pass_count / total_reports * 100) if total_reports > 0 else 0, 2),
        "fail_rate": round((fail_count / total_reports * 100) if total_reports > 0 else 0, 2),
        "review_rate": round((review_count / total_reports * 100) if total_reports > 0 else 0, 2),
        "total_checks_run": total_checks
    }


async def get_score_trends(session: Session, days: int = 30) -> List[dict]:
    """Get score trends over time."""
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    
    statement = (
        select(
            func.date(QCReportRecord.created_at).label('date'),
            func.avg(QCReportRecord.score).label('avg_score'),
            func.count(QCReportRecord.id).label('total_reports')
        )
        .where(QCReportRecord.created_at >= cutoff_date)
        .where(QCReportRecord.score.isnot(None))
        .group_by(func.date(QCReportRecord.created_at))
        .order_by(func.date(QCReportRecord.created_at))
    )
    
    result = await session.exec(statement)
    trends = []
    
    for row in result:
        pass_stmt = (
            select(func.count(QCReportRecord.id))
            .where(func.date(QCReportRecord.created_at) == row.date)
            .where(QCReportRecord.verdict == Verdict.PASS)
        )
        pass_result = await session.exec(pass_stmt)
        pass_count = pass_result.one() or 0
        
        trends.append({
            "date": row.date.isoformat(),
            "avg_score": round(row.avg_score, 2) if row.avg_score else 0.0,
            "total_reports": row.total_reports,
            "pass_rate": round((pass_count / row.total_reports * 100) if row.total_reports > 0 else 0, 2)
        })
    
    return trends


async def get_fail_rate_by_check(session: Session, days: int = 30) -> List[dict]:
    """Get fail rate by check type."""
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    
    fail_case = case((QCCheck.result == CheckResult.FAIL, 1), else_=0)

    statement = (
        select(
            QCCheck.check_name,
            QCCheck.category,
            func.count(QCCheck.id).label('total_runs'),
            func.sum(fail_case).label('fail_count')
        )
        .join(QCReportRecord, QCCheck.report_id == QCReportRecord.id)
        .where(QCReportRecord.created_at >= cutoff_date)
        .group_by(QCCheck.check_name, QCCheck.category)
        .order_by(func.sum(fail_case).desc())
    )
    
    result = await session.exec(statement)
    fail_rates = []
    
    for row in result:
        fail_rates.append({
            "check_name": row.check_name,
            "category": row.category,
            "total_runs": row.total_runs,
            "fail_count": row.fail_count or 0,
            "fail_rate": round((row.fail_count / row.total_runs * 100) if row.total_runs > 0 else 0, 2)
        })
    
    return fail_rates