from sqlmodel import Session, select
from typing import Optional, List
from uuid import UUID
from src.upload.models import UploadedFile, FileType


async def save_file_record(
    session: Session,
    report_id: UUID,
    file_type: str,
    original_filename: str,
    storage_path: str,
    size_bytes: int
) -> UploadedFile:
    """Save a file record to the database."""
    # Convert string to FileType enum
    file_type_enum = FileType(file_type)
    
    db_file = UploadedFile(
        report_id=report_id,
        file_type=file_type_enum,
        original_filename=original_filename,
        storage_path=storage_path,
        size_bytes=size_bytes
    )
    
    session.add(db_file)
    await session.commit()
    await session.refresh(db_file)
    return db_file


async def list_by_report(session: Session, report_id: UUID) -> List[UploadedFile]:
    """List all files for a specific report."""
    statement = select(UploadedFile).where(UploadedFile.report_id == report_id)
    result = await session.exec(statement)
    return result.all()


async def get_file_by_id(session: Session, file_id: UUID) -> Optional[UploadedFile]:
    """Get a file by ID."""
    statement = select(UploadedFile).where(UploadedFile.id == file_id)
    result = await session.exec(statement)
    return result.first()


async def delete_file(session: Session, file_id: UUID) -> bool:
    """Delete a file record."""
    file = await get_file_by_id(session, file_id)
    if not file:
        return False
    
    await session.delete(file)
    await session.commit()
    return True
