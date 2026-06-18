from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID, uuid4
from enum import Enum


class Status(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETE = "complete"
    FAILED = "failed"


class Verdict(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    REVIEW = "REVIEW"


class CheckResult(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    REVIEW = "REVIEW"


class CheckSeverity(str, Enum):
    CRITICAL = "critical"
    MAJOR = "major"
    MINOR = "minor"


class QCReportRecord(SQLModel, table=True):
    __tablename__ = "qc_reports"
    
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", index=True)
    job_name: str = Field(max_length=255)
    status: Status = Field(default=Status.PENDING, index=True)
    score: Optional[float] = Field(default=None)
    verdict: Optional[Verdict] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = Field(default=None)
    
    # Relationships
    user: "User" = Relationship(back_populates="qc_reports")
    uploaded_files: List["UploadedFile"] = Relationship(back_populates="report")
    qc_checks: List["QCCheck"] = Relationship(back_populates="report")
    overrides: List["OverrideAudit"] = Relationship(back_populates="report")


class QCCheck(SQLModel, table=True):
    __tablename__ = "qc_checks"
    
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    report_id: UUID = Field(foreign_key="qc_reports.id", index=True)
    check_name: str = Field(max_length=255, index=True)
    category: str = Field(max_length=255, index=True)
    weight: float = Field(default=0.0)
    result: CheckResult = Field(index=True)
    severity: CheckSeverity = Field(index=True)
    detail: str = Field(default="")
    is_overridden: bool = Field(default=False)
    override_comment: Optional[str] = Field(default=None, max_length=1024)
    overridden_by: Optional[UUID] = Field(foreign_key="users.id", default=None)
    
    # Relationships
    report: QCReportRecord = Relationship(back_populates="qc_checks")
