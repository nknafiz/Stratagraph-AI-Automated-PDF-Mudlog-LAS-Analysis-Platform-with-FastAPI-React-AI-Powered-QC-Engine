from typing import Dict, Any
from .base import CheckRunner, CheckOutput, CheckResult, CheckSeverity


class WellInfoConsistencyCheck(CheckRunner):
    """
    Check that UWI, well name, and operator match across all uploaded files.
    Critical check with weight 10.
    """
    
    def __init__(self):
        super().__init__(weight=10.0, severity=CheckSeverity.CRITICAL)
    
    def get_check_name(self) -> str:
        return "well_info_consistency"
    
    def get_category(self) -> str:
        return "well_info"
    
    async def run(self, data: Dict[str, Any]) -> CheckOutput:
        """
        Check consistency of well information across all files.
        
        Expected data structure:
        {
            "daily_report": {"uwi": str, "well_name": str, "operator": str},
            "mudlog_1in": {"uwi": str, "well_name": str, "operator": str},
            "mudlog_5in": {"uwi": str, "well_name": str, "operator": str},
            "las": {"uwi": str, "well_name": str, "operator": str}
        }
        """
        try:
            files_data = data.get("files", {})
            
            if not files_data:
                return self._create_output(
                    CheckResult.FAIL,
                    "No file data provided for well info consistency check"
                )
            
            # Extract well info from each available file
            well_infos = []
            for file_type, file_data in files_data.items():
                if file_data and isinstance(file_data, dict):
                    uwi = file_data.get("uwi")
                    well_name = file_data.get("well_name")
                    operator = file_data.get("operator")
                    
                    if uwi or well_name or operator:
                        well_infos.append({
                            "file_type": file_type,
                            "uwi": uwi,
                            "well_name": well_name,
                            "operator": operator
                        })
            
            if len(well_infos) < 2:
                return self._create_output(
                    CheckResult.REVIEW,
                    f"Insufficient files for comparison ({len(well_infos)} files with well info)",
                    metadata={"file_count": len(well_infos)}
                )
            
            # Check consistency
            inconsistencies = []
            
            # Check UWI consistency
            uwis = [info["uwi"] for info in well_infos if info["uwi"]]
            if uwis and len(set(uwis)) > 1:
                inconsistencies.append(f"UWI mismatch: {set(uwis)}")
            
            # Check well name consistency
            well_names = [info["well_name"] for info in well_infos if info["well_name"]]
            if well_names and len(set(well_names)) > 1:
                inconsistencies.append(f"Well name mismatch: {set(well_names)}")
            
            # Check operator consistency
            operators = [info["operator"] for info in well_infos if info["operator"]]
            if operators and len(set(operators)) > 1:
                inconsistencies.append(f"Operator mismatch: {set(operators)}")
            
            if inconsistencies:
                return self._create_output(
                    CheckResult.FAIL,
                    "; ".join(inconsistencies),
                    metadata={
                        "inconsistencies": inconsistencies,
                        "well_infos": well_infos
                    }
                )
            
            return self._create_output(
                CheckResult.PASS,
                "Well information is consistent across all files",
                metadata={"well_infos": well_infos}
            )
            
        except Exception as e:
            return self._create_output(
                CheckResult.FAIL,
                f"Well info check failed with error: {str(e)}"
            )
