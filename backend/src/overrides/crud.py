from sqlmodel import Session, select
from typing import Optional, List
from uuid import UUID
from src.overrides.models import Override, OverrideAudit
from src.qc_engine.crud import get_check_by_id, update_check_override
from src.reports.models import CheckResult


async def create_override(
    session: Session,
    check_id: UUID,
    overridden_by: UUID,
    override_comment: str
) -> Override:
    """Create an override record."""
    # Get the check to get previous result
    check = await get_check_by_id(session, check_id)
    if not check:
        raise ValueError("Check not found")
    
    # Create override record
    db_override = Override(
        check_id=check_id,
        overridden_by=overridden_by,
        override_comment=override_comment
    )
    
    session.add(db_override)
    await session.commit()
    await session.refresh(db_override)
    
    # Update the check with override info
    await update_check_override(session, check_id, override_comment, overridden_by)
    
    return db_override


async def list_by_report(session: Session, report_id: UUID) -> List[OverrideAudit]:
    """List all override audit entries for a report."""
    statement = select(OverrideAudit).where(OverrideAudit.report_id == report_id)
    result = await session.exec(statement)
    return result.all()


async def get_override_by_check(session: Session, check_id: UUID) -> Optional[Override]:
    """Get override record by check ID."""
    statement = select(Override).where(Override.check_id == check_id)
    result = await session.exec(statement)
    return result.first()
