from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from uuid import UUID
from src.reports.models import Status, Verdict


class ReportCreate(BaseModel):
    job_name: str = Field(..., min_length=1, max_length=255)


class ReportSummary(BaseModel):
    id: UUID
    job_name: str
    status: Status
    score: Optional[float] = None
    verdict: Optional[Verdict] = None
    created_at: datetime
    completed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class ReportDetail(ReportSummary):
    user_id: UUID
    uploaded_files: List[dict]
    qc_checks: List[dict]


class ReportListResponse(BaseModel):
    reports: List[ReportSummary]
    total: int
    skip: int
    limit: int
