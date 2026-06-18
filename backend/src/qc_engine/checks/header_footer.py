from typing import Dict, Any, Optional, List, Set
from .base import CheckRunner, CheckOutput, CheckResult, CheckSeverity


class HeaderFooterCompletenessCheck(CheckRunner):
    """
    Check that well name, date, page number, company are present in all page headers/footers.
    Minor check with weight 6.
    """
    
    def __init__(self):
        super().__init__(weight=6.0, severity=CheckSeverity.MINOR)
    
    def get_check_name(self) -> str:
        return "header_footer_completeness"
    
    def get_category(self) -> str:
        return "document_structure"
    
    REQUIRED_FIELDS = {"well_name", "date", "page_number", "company"}
    
    def _extract_headers_footers(self, file_data: Optional[Dict]) -> Optional[List[Dict]]:
        """
        Extract header/footer data from PDF files.
        Returns list of page header/footer data.
        """
        if not file_data or not isinstance(file_data, dict):
            return None
        
            headers_footers = file_data.get("headers_footers")
            if headers_footers and isinstance(headers_footers, list):
                return headers_footers
        
        return None
    
    async def run(self, data: Dict[str, Any]) -> CheckOutput:
        """
        Check header/footer completeness in PDF files.
        
        Expected data structure:
        {
            "daily_report": {
                "headers_footers": [
                    {"page": 1, "header": {...}, "footer": {...}},
                    ...
                ]
            },
            "mudlog_1in": {...},
            "mudlog_5in": {...}
        }
        """
        try:
            files_data = data.get("files", {})
            
            results = {}
            total_pages = 0
            total_missing = 0
            
            for file_type in ["daily_report", "mudlog_1in", "mudlog_5in"]:
                file_data = files_data.get(file_type)
                if not file_data:
                    continue
                
                headers_footers = self._extract_headers_footers(file_data)
                if not headers_footers:
                    results[file_type] = {"status": "no_data"}
                    continue
                
                file_results = {
                    "pages": len(headers_footers),
                    "missing_fields": []
                }
                
                for page_data in headers_footers:
                    if not isinstance(page_data, dict):
                        continue
                    
                    page_num = page_data.get("page", "unknown")
                    header = page_data.get("header", {})
                    footer = page_data.get("footer", {})
                    
                    # Combine header and footer fields
                    all_fields = {**header, **footer}
                    
                    # Check for required fields
                    missing_on_page = self.REQUIRED_FIELDS - set(all_fields.keys())
                    if missing_on_page:
                        file_results["missing_fields"].append({
                            "page": page_num,
                            "missing": list(missing_on_page)
                        })
                        total_missing += len(missing_on_page)
                
                total_pages += file_results["pages"]
                results[file_type] = file_results
            
            if total_missing > 0:
                return self._create_output(
                    CheckResult.FAIL,
                    f"Found {total_missing} missing required field(s) across {total_pages} page(s)",
                    metadata={
                        "required_fields": sorted(self.REQUIRED_FIELDS),
                        "results": results,
                        "total_missing": total_missing,
                        "total_pages": total_pages
                    }
                )
            
            if total_pages == 0:
                return self._create_output(
                    CheckResult.REVIEW,
                    "No header/footer data available for analysis"
                )
            
            return self._create_output(
                CheckResult.PASS,
                f"All required fields present in headers/footers across {total_pages} page(s)",
                metadata={
                    "required_fields": sorted(self.REQUIRED_FIELDS),
                    "results": results,
                    "total_pages": total_pages
                }
            )
            
        except Exception as e:
            return self._create_output(
                CheckResult.FAIL,
                f"Header/footer completeness check failed with error: {str(e)}"
            )
