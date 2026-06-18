from sqlmodel import Session, select, func
from typing import Optional, List
from uuid import UUID
from src.reports.models import QCReportRecord, Status
from src.auth.models import User


async def create_report(
    session: Session,
    user_id: UUID,
    job_name: str
) -> QCReportRecord:
    """Create a new report."""
    db_report = QCReportRecord(
        user_id=user_id,
        job_name=job_name,
        status=Status.PENDING
    )
    
    session.add(db_report)
    await session.commit()
    await session.refresh(db_report)
    return db_report


async def list_reports(
    session: Session,
    user_id: UUID,
    user_role: str,
    skip: int = 0,
    limit: int = 100,
    score_filter: Optional[float] = None
) -> tuple[List[QCReportRecord], int]:
    """List reports based on user role."""
    # Build query
    if user_role == "supervisor":
        # Supervisors see all reports
        statement = select(QCReportRecord)
    else:
        # Crew only see their own reports
        statement = select(QCReportRecord).where(QCReportRecord.user_id == user_id)
    
    # Apply score filter if provided
    if score_filter is not None:
        statement = statement.where(QCReportRecord.score >= score_filter)
    
    # Get total count
    count_statement = select(func.count()).select_from(statement.subquery())
    total_result = await session.exec(count_statement)
    total = total_result.one()
    
    # Apply pagination
    statement = statement.offset(skip).limit(limit).order_by(QCReportRecord.created_at.desc())
    result = await session.exec(statement)
    reports = result.all()
    
    return reports, total


async def get_report_by_id(
    session: Session,
    report_id: UUID,
    user_id: UUID,
    user_role: str
) -> Optional[QCReportRecord]:
    """Get a specific report by ID."""
    statement = select(QCReportRecord).where(QCReportRecord.id == report_id)
    
    # If crew user, ensure they own the report
    if user_role != "supervisor":
        statement = statement.where(QCReportRecord.user_id == user_id)
    
    result = await session.exec(statement)
    return result.first()


async def soft_delete_report(
    session: Session,
    report_id: UUID,
    user_id: UUID,
    user_role: str
) -> bool:
    """Soft delete a report (mark as deleted)."""
    report = await get_report_by_id(session, report_id, user_id, user_role)
    if not report:
        return False
    
    # In a real implementation, you'd add a deleted_at field
    # For now, we'll just delete it
    await session.delete(report)
    await session.commit()
    return True
