from typing import Dict, Any, Optional, List, Set
from .base import CheckRunner, CheckOutput, CheckResult, CheckSeverity


class LasRequiredCurvesCheck(CheckRunner):
    """
    Check that DEPT, GR, RHOB, NPHI, DT are present in LAS header.
    Major check with weight 7.
    """
    
    def __init__(self):
        super().__init__(weight=7.0, severity=CheckSeverity.MAJOR)
    
    def get_check_name(self) -> str:
        return "las_required_curves"
    
    def get_category(self) -> str:
        return "las_validation"
    
    REQUIRED_CURVES = {"DEPT", "GR", "RHOB", "NPHI", "DT"}
    
    def _extract_curves(self, file_data: Optional[Dict]) -> Optional[Set[str]]:
        """Extract curve mnemonics from LAS file data."""
        if not file_data or not isinstance(file_data, dict):
            return None
        
        curves = file_data.get("curves")
        if curves and isinstance(curves, (list, set)):
            return {str(curve).upper() for curve in curves}
        
        return None
    
    async def run(self, data: Dict[str, Any]) -> CheckOutput:
        """
        Check for required LAS curves.
        
        Expected data structure:
        {
            "las": {"curves": ["DEPT", "GR", "RHOB", "NPHI", "DT", ...]}
        }
        """
        try:
            files_data = data.get("files", {})
            las_data = files_data.get("las")
            
            curves = self._extract_curves(las_data)
            
            if not curves:
                return self._create_output(
                    CheckResult.REVIEW,
                    "LAS curve data not available"
                )
            
            missing_curves = self.REQUIRED_CURVES - curves
            present_curves = self.REQUIRED_CURVES & curves
            
            if missing_curves:
                return self._create_output(
                    CheckResult.FAIL,
                    f"Missing required curves: {', '.join(sorted(missing_curves))}",
                    metadata={
                        "required_curves": sorted(self.REQUIRED_CURVES),
                        "present_curves": sorted(present_curves),
                        "missing_curves": sorted(missing_curves),
                        "all_curves": sorted(curves)
                    }
                )
            
            return self._create_output(
                CheckResult.PASS,
                f"All required curves present: {', '.join(sorted(present_curves))}",
                metadata={
                    "required_curves": sorted(self.REQUIRED_CURVES),
                    "present_curves": sorted(present_curves),
                    "all_curves": sorted(curves)
                }
            )
            
        except Exception as e:
            return self._create_output(
                CheckResult.FAIL,
                f"LAS required curves check failed with error: {str(e)}"
            )
