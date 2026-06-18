from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime
from uuid import UUID, uuid4
from enum import Enum


class FileType(str, Enum):
    DAILY_REPORT = "daily_report"
    MUDLOG_1IN = "mudlog_1in"
    MUDLOG_5IN = "mudlog_5in"
    LAS = "las"
    GENERAL_PDF = "general_pdf"


class UploadedFile(SQLModel, table=True):
    __tablename__ = "uploaded_files"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    report_id: UUID = Field(foreign_key="qc_reports.id", index=True)
    file_type: str = Field()
    original_filename: str = Field(max_length=512)
    storage_path: str = Field(max_length=1024)
    size_bytes: int = Field(default=0)
    uploaded_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    report: "QCReportRecord" = Relationship(back_populates="uploaded_files")
