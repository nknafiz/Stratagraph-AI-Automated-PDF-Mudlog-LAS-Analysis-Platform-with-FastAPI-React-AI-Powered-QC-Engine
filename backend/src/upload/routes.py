from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form, BackgroundTasks
from sqlmodel.ext.asyncio.session import AsyncSession
from typing import Annotated
from uuid import UUID

from src.core.database import get_db
from src.core.dependencies import get_current_user
from src.core.exceptions import NotFoundError, FileUploadError
from src.upload.schemas import UploadResponse, FileMetadata, UploadRequest
from src.upload.crud import save_file_record, list_by_report, get_file_by_id, delete_file
from src.upload.service import storage_service
from src.upload.models import FileType
from src.auth.models import User
from src.qc_engine.routes import run_qc_background_task


router = APIRouter(prefix="/api/v1/reports", tags=["upload"])


@router.post("/{report_id}/upload", response_model=UploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_file(
    report_id: UUID,
    file: Annotated[UploadFile, File()],
    file_type: Annotated[str, Form()],
    background_tasks: BackgroundTasks,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)]
):
    """
    Upload a file to a report.
    
    Supported file types: daily_report, mudlog_1in, mudlog_5in, las, general_pdf
    """
    # Validate file type
    try:
        validated_type = FileType(file_type)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file type. Must be one of: {[t.value for t in FileType]}"
        )
    
    # Read file content
    file_content = await file.read()
    
    # Upload to Supabase or local storage
    try:
        storage_path, size_bytes = await storage_service.upload_file(
            file_content=file_content,
            filename=file.filename,
            file_type=validated_type.value
        )
    except FileUploadError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
    # Save file record to database
    db_file = await save_file_record(
        session=session,
        report_id=report_id,
        file_type=validated_type,
        original_filename=file.filename,
        storage_path=storage_path,
        size_bytes=size_bytes
    )
    
    # Auto-trigger QC analysis after file upload
    await session.refresh(current_user)
    user_id = current_user.id
    background_tasks.add_task(
        run_qc_background_task,
        report_id,
        user_id
    )
    
    return UploadResponse(
        file_id=db_file.id,
        file_type=db_file.file_type,
        original_filename=db_file.original_filename,
        storage_path=db_file.storage_path,
        size_bytes=db_file.size_bytes,
        uploaded_at=db_file.uploaded_at
    )


@router.get("/{report_id}/files", response_model=list[FileMetadata])
async def list_files(
    report_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)]
):
    """List all files for a report."""
    files = await list_by_report(session, report_id)
    return [FileMetadata.model_validate(f) for f in files]


@router.get("/files/{file_id}/download-url")
async def get_download_url(
    file_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)]
):
    """Get a signed download URL for a file."""
    db_file = await get_file_by_id(session, file_id)
    if not db_file:
        raise NotFoundError("File not found")
    
    try:
        signed_url = storage_service.get_signed_url(db_file.storage_path)
        return {"download_url": signed_url, "expires_in": 3600}
    except FileUploadError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.delete("/files/{file_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_file_endpoint(
    file_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)]
):
    """Delete a file."""
    db_file = await get_file_by_id(session, file_id)
    if not db_file:
        raise NotFoundError("File not found")
    
    # Delete from Supabase or local storage
    try:
        storage_service.delete_file(db_file.storage_path)
    except FileUploadError:
        # Continue with database deletion even if storage deletion fails
        pass
    
    # Delete from database
    await delete_file(session, file_id)