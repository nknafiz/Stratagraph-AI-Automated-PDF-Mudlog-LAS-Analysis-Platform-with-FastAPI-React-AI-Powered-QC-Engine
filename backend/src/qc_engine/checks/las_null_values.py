from typing import Dict, Any, Optional, List
from src.core.config import settings
from .base import CheckRunner, CheckOutput, CheckResult, CheckSeverity


class LasNullValueCheck(CheckRunner):
    """
    Check that no -9999.25 null values exist in critical curve sections (RHOB, GR).
    Major check with weight 6.
    """
    
    def __init__(self):
        super().__init__(weight=6.0, severity=CheckSeverity.MAJOR)
    
    def get_check_name(self) -> str:
        return "las_null_value_check"
    
    def get_category(self) -> str:
        return "las_validation"
    
    CRITICAL_CURVES = ["RHOB", "GR"]
    NULL_VALUE = -9999.25
    
    def _extract_curve_data(self, file_data: Optional[Dict], curve_name: str) -> Optional[List[float]]:
        """Extract curve data from LAS file."""
        if not file_data or not isinstance(file_data, dict):
            return None
        
        curve_data = file_data.get("curve_data", {})
        data = curve_data.get(curve_name.upper())
        
        if data and isinstance(data, list):
            return data
        
        return None
    
    async def run(self, data: Dict[str, Any]) -> CheckOutput:
        """
        Check for null values in critical LAS curves.
        
        Expected data structure:
        {
            "las": {
                "curve_data": {
                    "RHOB": [value1, value2, ...],
                    "GR": [value1, value2, ...],
                    ...
                }
            }
        }
        """
        try:
            files_data = data.get("files", {})
            las_data = files_data.get("las")
            
            if not las_data:
                return self._create_output(
                    CheckResult.REVIEW,
                    "LAS data not available"
                )
            
            null_value = settings.LAS_NULL_VALUE
            null_occurrences = {}
            total_points = {}
            
            for curve in self.CRITICAL_CURVES:
                curve_data = self._extract_curve_data(las_data, curve)
                
                if not curve_data:
                    null_occurrences[curve] = 0
                    total_points[curve] = 0
                    continue
                
                total_points[curve] = len(curve_data)
                null_count = sum(1 for value in curve_data if value == null_value)
                null_occurrences[curve] = null_count
            
            # Check if any null values found
            curves_with_nulls = {curve: count for curve, count in null_occurrences.items() if count > 0}
            
            if curves_with_nulls:
                total_nulls = sum(curves_with_nulls.values())
                return self._create_output(
                    CheckResult.FAIL,
                    f"Found {total_nulls} null value(s) ({null_value}) in critical curves",
                    metadata={
                        "null_value": null_value,
                        "null_occurrences": curves_with_nulls,
                        "total_points": total_points
                    }
                )
            
            return self._create_output(
                CheckResult.PASS,
                f"No null values found in critical curves: {', '.join(self.CRITICAL_CURVES)}",
                metadata={
                    "null_value": null_value,
                    "total_points": total_points
                }
            )
            
        except Exception as e:
            return self._create_output(
                CheckResult.FAIL,
                f"LAS null value check failed with error: {str(e)}"
            )
