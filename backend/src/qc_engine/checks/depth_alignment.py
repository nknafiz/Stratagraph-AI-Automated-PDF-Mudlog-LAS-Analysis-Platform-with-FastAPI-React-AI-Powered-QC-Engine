from typing import Dict, Any, Optional, Tuple
from .base import CheckRunner, CheckOutput, CheckResult, CheckSeverity


class DepthRangeAlignmentCheck(CheckRunner):
    """
    Check that daily report depth range overlaps with mudlog depth range.
    Critical check with weight 9.
    """
    
    def __init__(self):
        super().__init__(weight=9.0, severity=CheckSeverity.CRITICAL)
    
    def get_check_name(self) -> str:
        return "depth_range_alignment"
    
    def get_category(self) -> str:
        return "depth_alignment"
    
    def _extract_depth_range(self, file_data: Optional[Dict]) -> Optional[Tuple[float, float]]:
        """Extract (start_depth, end_depth) from file data."""
        if not file_data or not isinstance(file_data, dict):
            return None
        
        start_depth = file_data.get("start_depth")
        end_depth = file_data.get("end_depth")
        
        if start_depth is not None and end_depth is not None:
            try:
                return (float(start_depth), float(end_depth))
            except (ValueError, TypeError):
                return None
        
        return None
    
    def _ranges_overlap(self, range1: Tuple[float, float], range2: Tuple[float, float]) -> bool:
        """Check if two depth ranges overlap."""
        return not (range1[1] < range2[0] or range2[1] < range1[0])
    
    async def run(self, data: Dict[str, Any]) -> CheckOutput:
        """
        Check depth range alignment between daily report and mudlogs.
        
        Expected data structure:
        {
            "daily_report": {"start_depth": float, "end_depth": float},
            "mudlog_1in": {"start_depth": float, "end_depth": float},
            "mudlog_5in": {"start_depth": float, "end_depth": float}
        }
        """
        try:
            files_data = data.get("files", {})
            
            daily_report_data = files_data.get("daily_report")
            mudlog_1in_data = files_data.get("mudlog_1in")
            mudlog_5in_data = files_data.get("mudlog_5in")
            
            daily_report_range = self._extract_depth_range(daily_report_data)
            mudlog_1in_range = self._extract_depth_range(mudlog_1in_data)
            mudlog_5in_range = self._extract_depth_range(mudlog_5in_data)
            
            if not daily_report_range:
                return self._create_output(
                    CheckResult.REVIEW,
                    "Daily report depth range not available for comparison"
                )
            
            if not mudlog_1in_range and not mudlog_5in_range:
                return self._create_output(
                    CheckResult.REVIEW,
                    "No mudlog depth ranges available for comparison"
                )
            
            # Check overlap with available mudlogs
            overlaps = []
            non_overlaps = []
            
            if mudlog_1in_range:
                if self._ranges_overlap(daily_report_range, mudlog_1in_range):
                    overlaps.append("mudlog_1in")
                else:
                    non_overlaps.append("mudlog_1in")
            
            if mudlog_5in_range:
                if self._ranges_overlap(daily_report_range, mudlog_5in_range):
                    overlaps.append("mudlog_5in")
                else:
                    non_overlaps.append("mudlog_5in")
            
            if non_overlaps:
                return self._create_output(
                    CheckResult.FAIL,
                    f"Daily report depth range does not overlap with: {', '.join(non_overlaps)}",
                    metadata={
                        "daily_report_range": daily_report_range,
                        "mudlog_1in_range": mudlog_1in_range,
                        "mudlog_5in_range": mudlog_5in_range,
                        "overlaps": overlaps,
                        "non_overlaps": non_overlaps
                    }
                )
            
            return self._create_output(
                CheckResult.PASS,
                f"Daily report depth range overlaps with all available mudlogs: {', '.join(overlaps)}",
                metadata={
                    "daily_report_range": daily_report_range,
                    "mudlog_1in_range": mudlog_1in_range,
                    "mudlog_5in_range": mudlog_5in_range,
                    "overlaps": overlaps
                }
            )
            
        except Exception as e:
            return self._create_output(
                CheckResult.FAIL,
                f"Depth alignment check failed with error: {str(e)}"
            )
