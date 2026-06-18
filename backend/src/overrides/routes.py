from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel.ext.asyncio.session import AsyncSession
from typing import Annotated
from uuid import UUID

from src.core.database import get_db
from src.core.dependencies import get_current_user, require_supervisor
from src.core.exceptions import NotFoundError
from src.overrides.schemas import OverrideRequest, OverrideResponse, OverrideAuditEntry
from src.overrides.crud import create_override, list_by_report, get_override_by_check
from src.qc_engine.crud import get_check_by_id
from src.auth.models import User


router = APIRouter(prefix="/api/v1/checks", tags=["overrides"])


@router.patch("/{check_id}/override", response_model=OverrideResponse)
async def override_check(
    check_id: UUID,
    override_data: OverrideRequest,
    current_user: Annotated[User, Depends(require_supervisor)],
    session: Annotated[AsyncSession, Depends(get_db)]
):
    """Override a QC check result (supervisor only)."""
    # Verify check exists
    check = await get_check_by_id(session, check_id)
    if not check:
        raise NotFoundError("Check not found")
    
    # Create override
    try:
        override = await create_override(
            session,
            check_id,
            current_user.id,
            override_data.override_comment
        )
        
        return OverrideResponse(
            check_id=override.check_id,
            is_overridden=True,
            override_comment=override.override_comment,
            overridden_by=override.overridden_by,
            created_at=override.created_at
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.get("/{check_id}/override", response_model=OverrideResponse)
async def get_override(
    check_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)]
):
    """Get override information for a check."""
    override = await get_override_by_check(session, check_id)
    
    if not override:
        raise NotFoundError("No override found for this check")
    
    return OverrideResponse.model_validate(override)


@router.get("/reports/{report_id}/audit", response_model=list[OverrideAuditEntry])
async def get_override_audit(
    report_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)]
):
    """Get full override audit trail for a report."""
    audit_entries = await list_by_report(session, report_id)
    return [OverrideAuditEntry.model_validate(entry) for entry in audit_entries]
