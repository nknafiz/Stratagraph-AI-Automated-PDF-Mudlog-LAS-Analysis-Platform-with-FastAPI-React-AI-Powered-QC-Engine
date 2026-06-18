from sqlmodel import SQLModel, Field, Relationship
from typing import Optional
from datetime import datetime
from uuid import UUID, uuid4


class Override(SQLModel, table=True):
    __tablename__ = "overrides"
    
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    check_id: UUID = Field(foreign_key="qc_checks.id", unique=True, index=True)
    overridden_by: UUID = Field(foreign_key="users.id", index=True)
    override_comment: str = Field(max_length=1024)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    overridden_by_user: "User" = Relationship(back_populates="overrides")


class OverrideAudit(SQLModel, table=True):
    __tablename__ = "override_audit"
    
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    report_id: UUID = Field(foreign_key="qc_reports.id", index=True)
    check_id: UUID = Field(foreign_key="qc_checks.id", index=True)
    overridden_by: UUID = Field(foreign_key="users.id", index=True)
    previous_result: str = Field(max_length=50)
    new_result: str = Field(max_length=50)
    comment: str = Field(max_length=1024)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    report: "QCReportRecord" = Relationship(back_populates="overrides")
