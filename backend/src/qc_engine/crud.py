from sqlmodel import Session, select
from typing import Optional, List
from uuid import UUID
from src.reports.models import QCReportRecord, QCCheck, Status, CheckResult, CheckSeverity, Verdict
from src.qc_engine.orchestrator import QCReport
from datetime import datetime


async def save_report(session: Session, qc_report: QCReport) -> QCReportRecord:
    """Save QC report results to existing report record."""
    report_id = UUID(qc_report.report_id)

    # Fetch the existing report record
    statement = select(QCReportRecord).where(QCReportRecord.id == report_id)
    result = await session.exec(statement)
    db_report = result.first()

    if not db_report:
        raise ValueError(f"Report {report_id} not found in database")

    # Update existing report with QC results
    db_report.status = Status.COMPLETE
    db_report.score = qc_report.score
    db_report.verdict = Verdict(qc_report.verdict.value)
    db_report.completed_at = datetime.utcnow()

    session.add(db_report)
    await session.commit()
    await session.refresh(db_report)

    # Delete old checks if any (re-run case)
    old_checks_stmt = select(QCCheck).where(QCCheck.report_id == report_id)
    old_checks_result = await session.exec(old_checks_stmt)
    for old_check in old_checks_result.all():
        await session.delete(old_check)
    await session.commit()

    # Save individual checks with metadata including category scores and recommendations
    for check_data in qc_report.checks:
        # Prepare metadata with error details
        metadata = check_data.get("metadata", {})
        
        db_check = QCCheck(
            report_id=db_report.id,
            check_name=check_data["check_name"],
            category=check_data["category"],
            weight=check_data["weight"],
            result=CheckResult(check_data["result"]),
            severity=CheckSeverity(check_data["severity"]),
            detail=check_data["detail"],
            is_overridden=False
        )
        
        # Store metadata as JSON (includes errors with coordinates)
        if metadata:
            import json
            db_check.metadata = metadata
        
        session.add(db_check)

    await session.commit()
    return db_report


async def get_checks(session: Session, report_id: UUID) -> List[QCCheck]:
    """Get all checks for a report."""
    statement = select(QCCheck).where(QCCheck.report_id == report_id)
    result = await session.exec(statement)
    return result.all()


async def get_check_by_id(session: Session, check_id: UUID) -> Optional[QCCheck]:
    """Get a specific check by ID."""
    statement = select(QCCheck).where(QCCheck.id == check_id)
    result = await session.exec(statement)
    return result.first()


async def update_check_override(
    session: Session,
    check_id: UUID,
    override_comment: str,
    overridden_by: UUID
) -> Optional[QCCheck]:
    """Update a check with override information."""
    check = await get_check_by_id(session, check_id)
    if not check:
        return None

    check.is_overridden = True
    check.override_comment = override_comment
    check.overridden_by = overridden_by

    await session.commit()
    await session.refresh(check)
    return check