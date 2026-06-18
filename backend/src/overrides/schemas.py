from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from uuid import UUID


class OverrideRequest(BaseModel):
    override_comment: str = Field(..., min_length=1, max_length=1024)


class OverrideResponse(BaseModel):
    check_id: UUID
    is_overridden: bool
    override_comment: Optional[str] = None
    overridden_by: UUID
    created_at: datetime
    
    class Config:
        from_attributes = True


class OverrideAuditEntry(BaseModel):
    id: UUID
    report_id: UUID
    check_id: UUID
    overridden_by: UUID
    previous_result: str
    new_result: str
    comment: str
    created_at: datetime
    
    class Config:
        from_attributes = True
