from typing import Dict, Any, Optional, List, Set
from .base import CheckRunner, CheckOutput, CheckResult, CheckSeverity


class SectionCompletenessCheck(CheckRunner):
    """
    Check that all required report sections are present per client reporting standard.
    Minor check with weight 5.
    """
    
    def __init__(self):
        super().__init__(weight=5.0, severity=CheckSeverity.MINOR)
    
    def get_check_name(self) -> str:
        return "section_completeness"
    
    def get_category(self) -> str:
        return "document_structure"
    
    # Default required sections - can be customized per client
    DEFAULT_REQUIRED_SECTIONS = {
        "well_information",
        "drilling_parameters",
        "gas_analysis",
        "lithology",
        "show_description",
        "recommendations"
    }
    
    def _extract_sections(self, file_data: Optional[Dict]) -> Optional[Set[str]]:
        """Extract section names from document."""
        if not file_data or not isinstance(file_data, dict):
            return None
        
        sections = file_data.get("sections")
        if sections and isinstance(sections, (list, set)):
            return {str(section).lower() for section in sections}
        
        return None
    
    async def run(self, data: Dict[str, Any]) -> CheckOutput:
        """
        Check section completeness in reports.
        
        Expected data structure:
        {
            "daily_report": {"sections": ["well_information", "drilling_parameters", ...]},
            "mudlog_1in": {"sections": [...]},
            "mudlog_5in": {"sections": [...]}
        }
        """
        try:
            files_data = data.get("files", {})
            
            # Allow custom required sections via data
            required_sections = data.get("required_sections", self.DEFAULT_REQUIRED_SECTIONS)
            if isinstance(required_sections, list):
                required_sections = {s.lower() for s in required_sections}
            
            results = {}
            total_missing = 0
            
            for file_type in ["daily_report", "mudlog_1in", "mudlog_5in"]:
                file_data = files_data.get(file_type)
                if not file_data:
                    continue
                
                sections = self._extract_sections(file_data)
                if not sections:
                    results[file_type] = {"status": "no_data"}
                    continue
                
                missing_sections = required_sections - sections
                present_sections = required_sections & sections
                
                if missing_sections:
                    total_missing += len(missing_sections)
                    results[file_type] = {
                        "missing": sorted(missing_sections),
                        "present": sorted(present_sections),
                        "all_sections": sorted(sections)
                    }
                else:
                    results[file_type] = {
                        "missing": [],
                        "present": sorted(present_sections),
                        "all_sections": sorted(sections)
                    }
            
            if total_missing > 0:
                return self._create_output(
                    CheckResult.FAIL,
                    f"Found {total_missing} missing required section(s)",
                    metadata={
                        "required_sections": sorted(required_sections),
                        "results": results,
                        "total_missing": total_missing
                    }
                )
            
            if not results:
                return self._create_output(
                    CheckResult.REVIEW,
                    "No section data available for analysis"
                )
            
            return self._create_output(
                CheckResult.PASS,
                f"All required sections present in {len(results)} file(s)",
                metadata={
                    "required_sections": sorted(required_sections),
                    "results": results
                }
            )
            
        except Exception as e:
            return self._create_output(
                CheckResult.FAIL,
                f"Section completeness check failed with error: {str(e)}"
            )
