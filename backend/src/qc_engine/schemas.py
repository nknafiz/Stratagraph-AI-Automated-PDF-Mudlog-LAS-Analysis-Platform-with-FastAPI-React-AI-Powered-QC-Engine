from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID
from src.qc_engine.orchestrator import Verdict, CategoryScore


class QCRunRequest(BaseModel):
    """Request to run QC on a report."""
    report_id: UUID


class QCRunResponse(BaseModel):
    """Response from QC run."""
    report_id: UUID
    status: str
    score: Optional[float] = None
    verdict: Optional[Verdict] = None
    message: str


class QCStatusResponse(BaseModel):
    """Response for QC status polling."""
    report_id: UUID
    status: str
    progress: float
    score: Optional[float] = None
    verdict: Optional[Verdict] = None
    checks_completed: int
    total_checks: int


class DeficiencyReport(BaseModel):
    """Structured deficiency output for a failed check."""
    check_name: str
    category: str
    severity: str
    detail: str
    metadata: Optional[Dict[str, Any]] = None


class CategoryScoreResponse(BaseModel):
    """Response model for category scores."""
    category: str
    score: float
    total_checks: int
    passed_checks: int
    failed_checks: int
    review_checks: int
    errors: List[Dict[str, Any]]


class Recommendation(BaseModel):
    """AI-powered recommendation for improvement."""
    category: str
    severity: str
    priority: int
    score: float
    message: str
    error_count: int
    suggested_actions: List[str]


class QCReportDetail(BaseModel):
    """Full QC report with all check results."""
    report_id: UUID
    score: float
    verdict: Verdict
    total_checks: int
    passed_checks: int
    failed_checks: int
    review_checks: int
    checks: List[Dict[str, Any]]
    category_scores: Dict[str, CategoryScoreResponse]
    recommendations: List[Recommendation]
    created_at: datetime
    completed_at: Optional[datetime] = None
