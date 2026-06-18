from typing import Dict, Any, Optional, Dict as TypingDict
from .base import CheckRunner, CheckOutput, CheckResult, CheckSeverity


class LasUnitConsistencyCheck(CheckRunner):
    """
    Check that curve units match expected standard (m vs ft, g/cm3, us/ft).
    Minor check with weight 5.
    """
    
    def __init__(self):
        super().__init__(weight=5.0, severity=CheckSeverity.MINOR)
    
    def get_check_name(self) -> str:
        return "las_unit_consistency"
    
    def get_category(self) -> str:
        return "las_validation"
    
    # Expected units for common curves
    EXPECTED_UNITS = {
        "DEPT": {"m", "ft", "M", "FT"},
        "GR": {"API", "gAPI", "api"},
        "RHOB": {"g/cm3", "g/cc", "G/CC"},
        "NPHI": {"v/v", "frac", "%", "percent"},
        "DT": {"us/ft", "us/m", "microsec/ft"}
    }
    
    def _extract_curve_units(self, file_data: Optional[Dict]) -> Optional[TypingDict[str, str]]:
        """Extract curve units from LAS file."""
        if not file_data or not isinstance(file_data, dict):
            return None
        
        curve_units = file_data.get("curve_units")
        if curve_units and isinstance(curve_units, dict):
            return curve_units
        
        return None
    
    async def run(self, data: Dict[str, Any]) -> CheckOutput:
        """
        Check LAS unit consistency.
        
        Expected data structure:
        {
            "las": {
                "curve_units": {
                    "DEPT": "ft",
                    "GR": "API",
                    "RHOB": "g/cm3",
                    ...
                }
            }
        }
        """
        try:
            files_data = data.get("files", {})
            las_data = files_data.get("las")
            
            curve_units = self._extract_curve_units(las_data)
            
            if not curve_units:
                return self._create_output(
                    CheckResult.REVIEW,
                    "LAS curve unit data not available"
                )
            
            mismatches = {}
            matches = {}
            no_standard = {}
            
            for curve_name, unit in curve_units.items():
                curve_upper = curve_name.upper()
                
                if curve_upper not in self.EXPECTED_UNITS:
                    no_standard[curve_name] = unit
                    continue
                
                expected = self.EXPECTED_UNITS[curve_upper]
                if unit.upper() in [e.upper() for e in expected]:
                    matches[curve_name] = unit
                else:
                    mismatches[curve_name] = {
                        "actual": unit,
                        "expected": list(expected)
                    }
            
            if mismatches:
                return self._create_output(
                    CheckResult.FAIL,
                    f"Found {len(mismatches)} curve(s) with unit mismatches",
                    metadata={
                        "mismatches": mismatches,
                        "matches": matches,
                        "no_standard": no_standard
                    }
                )
            
            return self._create_output(
                CheckResult.PASS,
                f"All curve units match expected standards ({len(matches)} curves checked)",
                metadata={
                    "matches": matches,
                    "no_standard": no_standard
                }
            )
            
        except Exception as e:
            return self._create_output(
                CheckResult.FAIL,
                f"LAS unit consistency check failed with error: {str(e)}"
            )
