from typing import Dict, Any, Optional
from datetime import datetime
from .base import CheckRunner, CheckOutput, CheckResult, CheckSeverity


class DateConsistencyCheck(CheckRunner):
    """
    Check that report date matches mudlog header date.
    Critical check with weight 8.
    """
    
    def __init__(self):
        super().__init__(weight=8.0, severity=CheckSeverity.CRITICAL)
    
    def get_check_name(self) -> str:
        return "date_consistency"
    
    def get_category(self) -> str:
        return "date_consistency"
    
    def _parse_date(self, date_str: Optional[str]) -> Optional[datetime]:
        """Parse date string to datetime object."""
        if not date_str:
            return None
        
        # Try common date formats
        formats = [
            "%Y-%m-%d",
            "%Y/%m/%d",
            "%m/%d/%Y",
            "%d/%m/%Y",
            "%Y-%m-%d %H:%M:%S",
            "%Y/%m/%d %H:%M:%S",
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_str.strip(), fmt)
            except (ValueError, TypeError):
                continue
        
        return None
    
    async def run(self, data: Dict[str, Any]) -> CheckOutput:
        """
        Check date consistency between daily report and mudlogs.
        
        Expected data structure:
        {
            "daily_report": {"report_date": str},
            "mudlog_1in": {"header_date": str},
            "mudlog_5in": {"header_date": str}
        }
        """
        try:
            files_data = data.get("files", {})
            
            daily_report_data = files_data.get("daily_report")
            mudlog_1in_data = files_data.get("mudlog_1in")
            mudlog_5in_data = files_data.get("mudlog_5in")
            
            report_date_str = daily_report_data.get("report_date") if daily_report_data else None
            mudlog_1in_date_str = mudlog_1in_data.get("header_date") if mudlog_1in_data else None
            mudlog_5in_date_str = mudlog_5in_data.get("header_date") if mudlog_5in_data else None
            
            if not report_date_str:
                return self._create_output(
                    CheckResult.REVIEW,
                    "Daily report date not available for comparison"
                )
            
            report_date = self._parse_date(report_date_str)
            if not report_date:
                return self._create_output(
                    CheckResult.REVIEW,
                    f"Could not parse daily report date: {report_date_str}"
                )
            
            # Check against available mudlogs
            mismatches = []
            matches = []
            
            if mudlog_1in_date_str:
                mudlog_1in_date = self._parse_date(mudlog_1in_date_str)
                if mudlog_1in_date:
                    if report_date.date() == mudlog_1in_date.date():
                        matches.append("mudlog_1in")
                    else:
                        mismatches.append({
                            "file": "mudlog_1in",
                            "report_date": report_date_str,
                            "mudlog_date": mudlog_1in_date_str
                        })
                else:
                    mismatches.append({
                        "file": "mudlog_1in",
                        "error": f"Could not parse mudlog date: {mudlog_1in_date_str}"
                    })
            
            if mudlog_5in_date_str:
                mudlog_5in_date = self._parse_date(mudlog_5in_date_str)
                if mudlog_5in_date:
                    if report_date.date() == mudlog_5in_date.date():
                        matches.append("mudlog_5in")
                    else:
                        mismatches.append({
                            "file": "mudlog_5in",
                            "report_date": report_date_str,
                            "mudlog_date": mudlog_5in_date_str
                        })
                else:
                    mismatches.append({
                        "file": "mudlog_5in",
                        "error": f"Could not parse mudlog date: {mudlog_5in_date_str}"
                    })
            
            if not matches and not mismatches:
                return self._create_output(
                    CheckResult.REVIEW,
                    "No mudlog dates available for comparison"
                )
            
            if mismatches:
                return self._create_output(
                    CheckResult.FAIL,
                    f"Date mismatches found: {len(mismatches)}",
                    metadata={
                        "report_date": report_date_str,
                        "mismatches": mismatches,
                        "matches": matches
                    }
                )
            
            return self._create_output(
                CheckResult.PASS,
                f"Report date matches all available mudlogs: {', '.join(matches)}",
                metadata={
                    "report_date": report_date_str,
                    "matches": matches
                }
            )
            
        except Exception as e:
            return self._create_output(
                CheckResult.FAIL,
                f"Date consistency check failed with error: {str(e)}"
            )
