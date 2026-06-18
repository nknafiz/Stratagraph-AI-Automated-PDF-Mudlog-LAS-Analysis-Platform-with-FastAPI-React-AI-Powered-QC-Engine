from typing import Dict, Any
from fastapi.responses import Response
import json
from io import BytesIO
from datetime import datetime

# Optional WeasyPrint import for PDF generation
try:
    from weasyprint import HTML, CSS
    WEASYPRINT_AVAILABLE = True
except (ImportError, OSError):
    WEASYPRINT_AVAILABLE = False
    print("Warning: WeasyPrint not available. PDF export will be disabled.")


class ReportExportService:
    """Service for generating PDF and JSON exports of QC reports."""
    
    def generate_json_export(self, report_data: Dict[str, Any]) -> str:
        """Generate JSON export of QC report."""
        # Structure the JSON output
        export_data = {
            "report_id": str(report_data.get("id")),
            "job_name": report_data.get("job_name"),
            "score": report_data.get("score"),
            "verdict": report_data.get("verdict"),
            "status": report_data.get("status"),
            "created_at": report_data.get("created_at").isoformat() if report_data.get("created_at") else None,
            "completed_at": report_data.get("completed_at").isoformat() if report_data.get("completed_at") else None,
            "checks": report_data.get("qc_checks", []),
            "deficiencies": self._extract_deficiencies(report_data.get("qc_checks", []))
        }
        
        return json.dumps(export_data, indent=2, default=str)
    
    def generate_pdf_export(self, report_data: Dict[str, Any]) -> Response:
        """Generate PDF export of QC report using WeasyPrint."""
        if not WEASYPRINT_AVAILABLE:
            # Return error response if WeasyPrint is not available
            from fastapi import HTTPException, status
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="PDF export is not available. WeasyPrint system libraries are not installed."
            )
        
        # Create HTML template
        html_content = self._generate_html_report(report_data)
        
        # Generate PDF
        html_doc = HTML(string=html_content)
        pdf_bytes = html_doc.write_pdf()
        
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=qc_report_{report_data.get('id')}.pdf"
            }
        )
    
    def _extract_deficiencies(self, checks: list) -> list:
        """Extract failed checks as deficiencies."""
        deficiencies = []
        
        for check in checks:
            if check.get("result") in ["FAIL", "REVIEW"]:
                deficiencies.append({
                    "check_name": check.get("check_name"),
                    "category": check.get("category"),
                    "severity": check.get("severity"),
                    "detail": check.get("detail"),
                    "weight": check.get("weight"),
                    "is_overridden": check.get("is_overridden", False)
                })
        
        return deficiencies
    
    def _generate_html_report(self, report_data: Dict[str, Any]) -> str:
        """Generate HTML template for PDF report."""
        checks = report_data.get("qc_checks", [])
        deficiencies = self._extract_deficiencies(checks)
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <title>QC Report - {report_data.get('job_name')}</title>
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    margin: 40px;
                    line-height: 1.6;
                }}
                .header {{
                    border-bottom: 2px solid #333;
                    padding-bottom: 20px;
                    margin-bottom: 30px;
                }}
                .header h1 {{
                    color: #333;
                    margin: 0;
                }}
                .header .meta {{
                    color: #666;
                    margin-top: 10px;
                }}
                .summary {{
                    background: #f5f5f5;
                    padding: 20px;
                    border-radius: 5px;
                    margin-bottom: 30px;
                }}
                .score {{
                    font-size: 48px;
                    font-weight: bold;
                    color: {"green" if report_data.get("score", 0) >= 85 else "orange" if report_data.get("score", 0) >= 60 else "red"};
                }}
                .verdict {{
                    font-size: 24px;
                    font-weight: bold;
                    margin-top: 10px;
                }}
                .deficiencies {{
                    margin-top: 30px;
                }}
                .deficiency-item {{
                    border-left: 4px solid {"red" if d.get("severity") == "critical" else "orange" if d.get("severity") == "major" else "gray"};
                    padding-left: 15px;
                    margin-bottom: 15px;
                }}
                .severity-critical {{ color: red; }}
                .severity-major {{ color: orange; }}
                .severity-minor {{ color: gray; }}
                table {{
                    width: 100%;
                    border-collapse: collapse;
                    margin-top: 20px;
                }}
                th, td {{
                    border: 1px solid #ddd;
                    padding: 8px;
                    text-align: left;
                }}
                th {{
                    background-color: #f2f2f2;
                }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>Quality Control Report</h1>
                <div class="meta">
                    <p><strong>Job Name:</strong> {report_data.get('job_name')}</p>
                    <p><strong>Report ID:</strong> {report_data.get('id')}</p>
                    <p><strong>Date:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                </div>
            </div>
            
            <div class="summary">
                <h2>Summary</h2>
                <div class="score">{report_data.get('score', 0):.1f}%</div>
                <div class="verdict">{report_data.get('verdict', 'N/A')}</div>
                <p>Total Checks: {len(checks)} | Passed: {sum(1 for c in checks if c.get('result') == 'PASS')} | Failed: {sum(1 for c in checks if c.get('result') == 'FAIL')} | Review: {sum(1 for c in checks if c.get('result') == 'REVIEW')}</p>
            </div>
            
            {f'<div class="deficiencies"><h2>Deficiencies ({len(deficiencies)})</h2>' if deficiencies else ''}
            {"".join([f'''
                <div class="deficiency-item">
                    <h3 class="severity-{d.get('severity')}">{d.get('check_name')} ({d.get('severity').upper()})</h3>
                    <p><strong>Category:</strong> {d.get('category')}</p>
                    <p><strong>Detail:</strong> {d.get('detail')}</p>
                    <p><strong>Weight:</strong> {d.get('weight')}</p>
                    {f'<p><em>Overridden: {d.get("override_comment")}</em></p>' if d.get('is_overridden') else ''}
                </div>
            ''' for d in deficiencies]) if deficiencies else ''}
            {f'</div>' if deficiencies else ''}
            
            <h2>All Checks</h2>
            <table>
                <thead>
                    <tr>
                        <th>Check Name</th>
                        <th>Category</th>
                        <th>Result</th>
                        <th>Severity</th>
                        <th>Weight</th>
                    </tr>
                </thead>
                <tbody>
                    {"".join([f'''
                    <tr>
                        <td>{c.get('check_name')}</td>
                        <td>{c.get('category')}</td>
                        <td>{c.get('result')}</td>
                        <td>{c.get('severity')}</td>
                        <td>{c.get('weight')}</td>
                    </tr>
                    ''' for c in checks])}
                </tbody>
            </table>
        </body>
        </html>
        """
        
        return html


# Global export service instance
export_service = ReportExportService()
