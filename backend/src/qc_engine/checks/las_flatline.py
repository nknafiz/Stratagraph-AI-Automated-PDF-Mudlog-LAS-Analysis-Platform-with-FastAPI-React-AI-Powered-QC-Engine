from typing import Dict, Any, Optional, List, Tuple
from .base import CheckRunner, CheckOutput, CheckResult, CheckSeverity


class LasFlatlineDetectionCheck(CheckRunner):
    """
    Check that no curve has >50 consecutive identical values (stuck sensor indicator).
    Major check with weight 6.
    """
    
    def __init__(self):
        super().__init__(weight=6.0, severity=CheckSeverity.MAJOR)
    
    def get_check_name(self) -> str:
        return "las_flatline_detection"
    
    def get_category(self) -> str:
        return "las_validation"
    
    CONSECUTIVE_THRESHOLD = 50
    
    def _extract_all_curves(self, file_data: Optional[Dict]) -> Optional[Dict[str, List[float]]]:
        """Extract all curve data from LAS file."""
        if not file_data or not isinstance(file_data, dict):
            return None
        
        curve_data = file_data.get("curve_data", {})
        if curve_data and isinstance(curve_data, dict):
            return curve_data
        
        return None
    
    def _detect_flatline(self, data: List[float]) -> Optional[Tuple[int, int, float]]:
        """
        Detect flatline in curve data.
        Returns (start_index, length, value) if flatline found, None otherwise.
        """
        if not data or len(data) < self.CONSECUTIVE_THRESHOLD:
            return None
        
        max_consecutive = 1
        current_consecutive = 1
        current_value = data[0]
        flatline_start = 0
        flatline_value = current_value
        
        for i in range(1, len(data)):
            if data[i] == current_value:
                current_consecutive += 1
                if current_consecutive > max_consecutive:
                    max_consecutive = current_consecutive
                    flatline_start = i - current_consecutive + 1
                    flatline_value = current_value
            else:
                current_value = data[i]
                current_consecutive = 1
        
        if max_consecutive >= self.CONSECUTIVE_THRESHOLD:
            return (flatline_start, max_consecutive, flatline_value)
        
        return None
    
    async def run(self, data: Dict[str, Any]) -> CheckOutput:
        """
        Check for flatline detection in LAS curves.
        
        Expected data structure:
        {
            "las": {
                "curve_data": {
                    "CURVE1": [value1, value2, ...],
                    "CURVE2": [value1, value2, ...],
                    ...
                }
            }
        }
        """
        try:
            files_data = data.get("files", {})
            las_data = files_data.get("las")
            
            curve_data = self._extract_all_curves(las_data)
            
            if not curve_data:
                return self._create_output(
                    CheckResult.REVIEW,
                    "LAS curve data not available"
                )
            
            flatlines = {}
            
            for curve_name, data_points in curve_data.items():
                if not isinstance(data_points, list):
                    continue
                
                flatline_info = self._detect_flatline(data_points)
                if flatline_info:
                    start_idx, length, value = flatline_info
                    flatlines[curve_name] = {
                        "start_index": start_idx,
                        "length": length,
                        "value": value,
                        "total_points": len(data_points)
                    }
            
            if flatlines:
                return self._create_output(
                    CheckResult.FAIL,
                    f"Found flatlines in {len(flatlines)} curve(s) (>{self.CONSECUTIVE_THRESHOLD} consecutive identical values)",
                    metadata={
                        "threshold": self.CONSECUTIVE_THRESHOLD,
                        "flatlines": flatlines
                    }
                )
            
            return self._create_output(
                CheckResult.PASS,
                f"No flatlines detected in {len(curve_data)} curve(s)",
                metadata={
                    "threshold": self.CONSECUTIVE_THRESHOLD,
                    "curves_checked": list(curve_data.keys())
                }
            )
            
        except Exception as e:
            return self._create_output(
                CheckResult.FAIL,
                f"LAS flatline detection check failed with error: {str(e)}"
            )
