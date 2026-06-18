import os
import tempfile
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from typing import Annotated, Optional, Dict, Any
from uuid import UUID

from src.core.database import get_db
from src.core.dependencies import get_current_user
from src.core.exceptions import NotFoundError
from src.core.config import settings
from src.reports.schemas import ReportCreate, ReportSummary, ReportDetail, ReportListResponse
from src.reports.crud import create_report, list_reports, get_report_by_id, soft_delete_report
from src.reports.service import export_service
from src.reports.models import QCReportRecord, Status
from src.qc_engine.crud import get_checks, save_report
from src.upload.crud import list_by_report
from src.upload.service import storage_service
from src.auth.models import User, Role
from src.qc_engine.orchestrator import run_qc_orchestration
from src.qc_engine.pdf_extractor import extract_pdf_data
from src.qc_engine.las_parser import parse_las_file


# Global dict to track running QC jobs
running_jobs: Dict[str, Dict[str, Any]] = {}


router = APIRouter(prefix="/api/v1/reports", tags=["reports"])


@router.post("", response_model=ReportSummary, status_code=status.HTTP_201_CREATED)
async def create_report_endpoint(
    report_data: ReportCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)]
):
    """Create a new report job."""
    report = await create_report(session, current_user.id, report_data.job_name)
    return ReportSummary.model_validate(report)


@router.get("", response_model=ReportListResponse)
async def list_reports_endpoint(
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
    skip: int = 0,
    limit: int = 100,
    score_filter: Optional[float] = None
):
    """List reports (crew: own, supervisor: all)."""
    reports, total = await list_reports(
        session,
        current_user.id,
        current_user.role.value,
        skip=skip,
        limit=limit,
        score_filter=score_filter
    )
    
    return ReportListResponse(
        reports=[ReportSummary.model_validate(r) for r in reports],
        total=total,
        skip=skip,
        limit=limit
    )


@router.get("/{report_id}", response_model=ReportDetail)
async def get_report_endpoint(
    report_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)]
):
    """Get full report with checks and files."""
    report = await get_report_by_id(
        session,
        report_id,
        current_user.id,
        current_user.role.value
    )
    
    if not report:
        raise NotFoundError("Report not found")
    
    # Get related data
    checks = await get_checks(session, report_id)
    files = await list_by_report(session, report_id)
    
    return ReportDetail(
        id=report.id,
        job_name=report.job_name,
        status=report.status,
        score=report.score,
        verdict=report.verdict,
        created_at=report.created_at,
        completed_at=report.completed_at,
        user_id=report.user_id,
        uploaded_files=[{
            "id": f.id,
            "file_type": f.file_type.value,
            "original_filename": f.original_filename,
            "size_bytes": f.size_bytes,
            "uploaded_at": f.uploaded_at
        } for f in files],
        qc_checks=[{
            "id": c.id,
            "check_name": c.check_name,
            "category": c.category,
            "weight": c.weight,
            "result": c.result.value,
            "severity": c.severity.value,
            "detail": c.detail,
            "is_overridden": c.is_overridden,
            "override_comment": c.override_comment
        } for c in checks]
    )


@router.delete("/{report_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_report_endpoint(
    report_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)]
):
    """Soft delete a report."""
    success = await soft_delete_report(
        session,
        report_id,
        current_user.id,
        current_user.role.value
    )
    
    if not success:
        raise NotFoundError("Report not found")


@router.get("/{report_id}/export/json")
async def export_json(
    report_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)]
):
    """Export report as JSON."""
    report = await get_report_by_id(
        session,
        report_id,
        current_user.id,
        current_user.role.value
    )
    
    if not report:
        raise NotFoundError("Report not found")
    
    # Get related data
    checks = await get_checks(session, report_id)
    
    report_data = {
        "id": report.id,
        "job_name": report.job_name,
        "score": report.score,
        "verdict": report.verdict.value if report.verdict else None,
        "status": report.status.value,
        "created_at": report.created_at,
        "completed_at": report.completed_at,
        "qc_checks": [{
            "id": c.id,
            "check_name": c.check_name,
            "category": c.category,
            "weight": c.weight,
            "result": c.result.value,
            "severity": c.severity.value,
            "detail": c.detail,
            "is_overridden": c.is_overridden,
            "override_comment": c.override_comment
        } for c in checks]
    }
    
    json_content = export_service.generate_json_export(report_data)
    
    from fastapi.responses import Response
    return Response(
        content=json_content,
        media_type="application/json",
        headers={
            "Content-Disposition": f"attachment; filename=qc_report_{report_id}.json"
        }
    )


@router.get("/{report_id}/export/pdf")
async def export_pdf(
    report_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)]
):
    """Export report as PDF."""
    report = await get_report_by_id(
        session,
        report_id,
        current_user.id,
        current_user.role.value
    )
    
    if not report:
        raise NotFoundError("Report not found")
    
    # Get related data
    checks = await get_checks(session, report_id)
    
    report_data = {
        "id": report.id,
        "job_name": report.job_name,
        "score": report.score,
        "verdict": report.verdict.value if report.verdict else None,
        "status": report.status.value,
        "created_at": report.created_at,
        "completed_at": report.completed_at,
        "qc_checks": [{
            "id": c.id,
            "check_name": c.check_name,
            "category": c.category,
            "weight": c.weight,
            "result": c.result.value,
            "severity": c.severity.value,
            "detail": c.detail,
            "is_overridden": c.is_overridden,
            "override_comment": c.override_comment
        } for c in checks]
    }
    
    return export_service.generate_pdf_export(report_data)


def run_qc_background_task_sync_wrapper(
    report_id: UUID,
    user_id: UUID
):
    """Sync wrapper for background task using synchronous SQLAlchemy operations."""
    from src.core.database import engine
    from sqlmodel import Session, select
    from src.qc_engine.orchestrator import run_qc_orchestration
    from src.qc_engine.pdf_extractor import extract_pdf_data
    from src.qc_engine.las_parser import parse_las_file
    from src.qc_engine.crud import save_report
    from src.upload.crud import list_by_report
    from src.reports.models import QCReportRecord, Status
    
    try:
        running_jobs[str(report_id)] = {"progress": 0.0}
        
        with Session(engine) as session:
            files = list_by_report(session, report_id)
            
            data = {"files": {}}
            
            for file in files:
                tmp_path = None
                try:
                    # Read file from local storage instead of Supabase
                    if storage_service.use_local_storage:
                        local_path = os.path.join(
                            storage_service.local_upload_dir,
                            file.storage_path
                        )
                        if os.path.exists(local_path):
                            with open(local_path, 'rb') as f:
                                file_bytes = f.read()
                        else:
                            print(f"Local file not found: {local_path}")
                            continue
                    else:
                        file_bytes = storage_service.client.storage.from_(
                            settings.SUPABASE_BUCKET
                        ).download(file.storage_path)
                    
                    # file_type is now a string, not an enum
                    file_type_str = file.file_type
                    suffix = ".las" if file_type_str == "las" else ".pdf"
                    
                    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                        tmp.write(file_bytes)
                        tmp_path = tmp.name
                    
                    if file_type_str in ["daily_report", "mudlog_1in", "mudlog_5in", "general_pdf"]:
                        # Use sync version of extract_pdf_data if available, otherwise run async in loop
                        import asyncio
                        loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(loop)
                        try:
                            parsed_data = loop.run_until_complete(extract_pdf_data(tmp_path, file_type_str))
                        finally:
                            loop.close()
                        data["files"][file_type_str] = parsed_data
                    elif file_type_str == "las":
                        # Use sync version of parse_las_file if available, otherwise run async in loop
                        import asyncio
                        loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(loop)
                        try:
                            parsed_data = loop.run_until_complete(parse_las_file(tmp_path))
                        finally:
                            loop.close()
                        data["files"]["las"] = parsed_data
                
                except Exception as e:
                    print(f"Error parsing file {file.id}: {e}")
                finally:
                    if tmp_path and os.path.exists(tmp_path):
                        os.unlink(tmp_path)
            
            running_jobs[str(report_id)]["progress"] = 50.0
            
            # Run QC orchestration (this is async, so we need to run it in a loop)
            import asyncio
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                qc_report = loop.run_until_complete(run_qc_orchestration(data, str(report_id)))
            finally:
                loop.close()
            
            running_jobs[str(report_id)]["progress"] = 80.0
            
            # Save report with proper session handling
            save_report(session, qc_report)
            
            running_jobs[str(report_id)]["progress"] = 100.0
            
            if str(report_id) in running_jobs:
                del running_jobs[str(report_id)]
        
    except Exception as e:
        print(f"Background task error: {e}")
        try:
            with Session(engine) as session:
                statement = select(QCReportRecord).where(QCReportRecord.id == report_id)
                report = session.exec(statement).first()
                if report:
                    report.status = Status.FAILED
                    session.add(report)
                    session.commit()
        except Exception as inner_e:
            print(f"Failed to mark report as failed: {inner_e}")
        
        if str(report_id) in running_jobs:
            del running_jobs[str(report_id)]


@router.post("/{report_id}/run", status_code=status.HTTP_200_OK)
async def run_qc_endpoint(
    report_id: UUID,
    background_tasks: BackgroundTasks,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)]
):
    """Run QC analysis on a report."""
    # Check if report exists and belongs to user
    report = await get_report_by_id(
        session,
        report_id,
        current_user.id,
        current_user.role.value
    )
    
    if not report:
        raise NotFoundError("Report not found")
    
    # Check if already running
    if str(report_id) in running_jobs:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="QC analysis already in progress"
        )
    
    # Start background task
    background_tasks.add_task(run_qc_background_task_sync_wrapper, report_id, current_user.id)
    
    return {"message": "QC analysis started", "report_id": str(report_id)}


@router.get("/{report_id}/status")
async def get_qc_status_endpoint(
    report_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)]
):
    """Get QC analysis status."""
    # Check if report exists and belongs to user
    report = await get_report_by_id(
        session,
        report_id,
        current_user.id,
        current_user.role.value
    )
    
    if not report:
        raise NotFoundError("Report not found")
    
    # Check if running
    if str(report_id) in running_jobs:
        return {
            "status": "running",
            "progress": running_jobs[str(report_id)]["progress"]
        }
    
    # Return report status
    return {
        "status": report.status.value,
        "progress": 100.0 if report.status == Status.COMPLETE else 0.0
    }


@router.get("/{report_id}/detail", response_model=ReportDetail)
async def get_qc_detail_endpoint(
    report_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)]
):
    """Get detailed QC report with category scores and recommendations."""
    report = await get_report_by_id(
        session,
        report_id,
        current_user.id,
        current_user.role.value
    )
    
    if not report:
        raise NotFoundError("Report not found")
    
    # Get related data
    checks = await get_checks(session, report_id)
    files = await list_by_report(session, report_id)
    
    return ReportDetail(
        id=report.id,
        job_name=report.job_name,
        status=report.status,
        score=report.score,
        verdict=report.verdict,
        created_at=report.created_at,
        completed_at=report.completed_at,
        user_id=report.user_id,
        uploaded_files=[{
            "id": f.id,
            "file_type": f.file_type.value,
            "original_filename": f.original_filename,
            "size_bytes": f.size_bytes,
            "uploaded_at": f.uploaded_at
        } for f in files],
        qc_checks=[{
            "id": c.id,
            "check_name": c.check_name,
            "category": c.category,
            "weight": c.weight,
            "result": c.result.value,
            "severity": c.severity.value,
            "detail": c.detail,
            "is_overridden": c.is_overridden,
            "override_comment": c.override_comment
        } for c in checks]
    )
