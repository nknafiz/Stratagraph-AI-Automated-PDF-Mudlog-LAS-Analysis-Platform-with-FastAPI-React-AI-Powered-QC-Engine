from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from uuid import UUID
from src.upload.models import FileType


class FileMetadata(BaseModel):
    id: UUID
    file_type: FileType
    original_filename: str
    size_bytes: int
    uploaded_at: datetime
    
    class Config:
        from_attributes = True


class UploadResponse(BaseModel):
    file_id: UUID
    file_type: FileType
    original_filename: str
    storage_path: str
    size_bytes: int
    uploaded_at: datetime


class UploadRequest(BaseModel):
    file_type: FileType
