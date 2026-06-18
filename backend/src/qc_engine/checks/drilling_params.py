from typing import Dict, Any, Optional, List
from .base import CheckRunner, CheckOutput, CheckResult, CheckSeverity


class DrillingParamAnomalyCheck(CheckRunner):
    """
    Check that WOB, RPM, flow are not simultaneously zeroed during active drilling.
    Major check with weight 7.
    """
    
    def __init__(self):
        super().__init__(weight=7.0, severity=CheckSeverity.MAJOR)
    
    def get_check_name(self) -> str:
        return "drilling_param_anomaly"
    
    def get_category(self) -> str:
        return "drilling_params"
    
    def _extract_drilling_params(self, file_data: Optional[Dict]) -> Optional[List[Dict]]:
        """
        Extract drilling parameters from daily report.
        Returns list of time-indexed parameter readings.
        """
        if not file_data or not isinstance(file_data, dict):
            return None
        
        params = file_data.get("drilling_parameters")
        if params and isinstance(params, list):
            return params
        
        return None
    
    async def run(self, data: Dict[str, Any]) -> CheckOutput:
        """
        Check for drilling parameter anomalies.
        
        Expected data structure:
        {
            "daily_report": {
                "drilling_parameters": [
                    {"time": str, "wob": float, "rpm": float, "flow": float, "is_drilling": bool},
                    ...
                ]
            }
        }
        """
        try:
            files_data = data.get("files", {})
            daily_report_data = files_data.get("daily_report")
            
            drilling_params = self._extract_drilling_params(daily_report_data)
            
            if not drilling_params:
                return self._create_output(
                    CheckResult.REVIEW,
                    "Drilling parameter data not available"
                )
            
            anomalies = []
            zero_count = 0
            
            for entry in drilling_params:
                if not isinstance(entry, dict):
                    continue
                
                is_drilling = entry.get("is_drilling", False)
                if not is_drilling:
                    continue
                
                wob = entry.get("wob", 0)
                rpm = entry.get("rpm", 0)
                flow = entry.get("flow", 0)
                
                # Check if all three are zero during active drilling
                if wob == 0 and rpm == 0 and flow == 0:
                    anomalies.append({
                        "time": entry.get("time", "unknown"),
                        "wob": wob,
                        "rpm": rpm,
                        "flow": flow
                    })
                    zero_count += 1
            
            if anomalies:
                return self._create_output(
                    CheckResult.FAIL,
                    f"Found {zero_count} instances where WOB, RPM, and flow are simultaneously zero during active drilling",
                    metadata={
                        "anomaly_count": zero_count,
                        "anomalies": anomalies[:10],  # Limit to first 10 for brevity
                        "total_entries": len(drilling_params)
                    }
                )
            
            return self._create_output(
                CheckResult.PASS,
                f"No drilling parameter anomalies found in {len(drilling_params)} entries",
                metadata={
                    "total_entries": len(drilling_params)
                }
            )
            
        except Exception as e:
            return self._create_output(
                CheckResult.FAIL,
                f"Drilling parameter anomaly check failed with error: {str(e)}"
            )
