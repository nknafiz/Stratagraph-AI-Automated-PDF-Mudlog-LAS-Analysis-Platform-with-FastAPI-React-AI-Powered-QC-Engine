from uuid import UUID
from fastapi import APIRouter

router = APIRouter()
async def run_qc_background_task(
    report_id: UUID,
    user_id: UUID
):
    """Background task to run QC analysis on uploaded files."""
    from src.core.database import async_engine
    
    async with AsyncSession(async_engine) as session:
        try:
            running_jobs[str(report_id)] = {"progress": 0.0}
            
            files = await list_by_report(session, report_id)
            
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
                        parsed_data = await extract_pdf_data(tmp_path, file_type_str)
                        data["files"][file_type_str] = parsed_data
                    elif file_type_str == "las":
                        parsed_data = await parse_las_file(tmp_path)
                        data["files"]["las"] = parsed_data
                
                except Exception as e:
                    print(f"Error parsing file {file.id}: {e}")
                finally:
                    if tmp_path and os.path.exists(tmp_path):
                        os.unlink(tmp_path)
            
            running_jobs[str(report_id)]["progress"] = 50.0
            
            qc_report = await run_qc_orchestration(data, str(report_id))
            
            running_jobs[str(report_id)]["progress"] = 80.0
            
            # Save report with proper session handling
            await save_report(session, qc_report)
            
            running_jobs[str(report_id)]["progress"] = 100.0
            
            if str(report_id) in running_jobs:
                del running_jobs[str(report_id)]
        
        except Exception as e:
            print(f"Background task error: {e}")
            try:
                statement = select(QCReportRecord).where(QCReportRecord.id == report_id)
                result = await session.exec(statement)
                report = result.first()
                if report:
                    report.status = Status.FAILED
                    session.add(report)
                    await session.commit()
            except Exception as inner_e:
                print(f"Failed to mark report as failed: {inner_e}")
            
            if str(report_id) in running_jobs:
                del running_jobs[str(report_id)]
