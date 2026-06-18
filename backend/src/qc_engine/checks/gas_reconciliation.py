from typing import Dict, Any, Optional, List
from .base import CheckRunner, CheckOutput, CheckResult, CheckSeverity


class GasReconciliationCheck(CheckRunner):
    """
    Check that total gas ≈ C1+C2+C3+iC4+nC4+iC5+nC5 within ±5% tolerance.
    Major check with weight 8.
    """
    
    def __init__(self):
        super().__init__(weight=8.0, severity=CheckSeverity.MAJOR)
    
    def get_check_name(self) -> str:
        return "total_gas_reconciliation"
    
    def get_category(self) -> str:
        return "gas_reconciliation"
    
    def _extract_gas_components(self, file_data: Optional[Dict]) -> Optional[Dict[str, float]]:
        """Extract gas components from file data."""
        if not file_data or not isinstance(file_data, dict):
            return None
        
        components = {}
        component_names = ["total_gas", "C1", "C2", "C3", "iC4", "nC4", "iC5", "nC5"]
        
        for name in component_names:
            value = file_data.get(name.lower()) or file_data.get(name)
            if value is not None:
                try:
                    components[name] = float(value)
                except (ValueError, TypeError):
                    pass
        
        if components:
            return components
        return None
    
    async def run(self, data: Dict[str, Any]) -> CheckOutput:
        """
        Check gas component reconciliation.
        
        Expected data structure:
        {
            "daily_report": {
                "total_gas": float,
                "C1": float, "C2": float, "C3": float,
                "iC4": float, "nC4": float, "iC5": float, "nC5": float
            }
        }
        """
        try:
            files_data = data.get("files", {})
            daily_report_data = files_data.get("daily_report")
            
            gas_data = self._extract_gas_components(daily_report_data)
            
            if not gas_data:
                return self._create_output(
                    CheckResult.REVIEW,
                    "Gas component data not available in daily report"
                )
            
            total_gas = gas_data.get("total_gas")
            if total_gas is None:
                return self._create_output(
                    CheckResult.REVIEW,
                    "Total gas value not available"
                )
            
            # Calculate sum of components
            component_sum = 0.0
            missing_components = []
            
            for component in ["C1", "C2", "C3", "iC4", "nC4", "iC5", "nC5"]:
                value = gas_data.get(component)
                if value is not None:
                    component_sum += value
                else:
                    missing_components.append(component)
            
            if missing_components:
                return self._create_output(
                    CheckResult.REVIEW,
                    f"Missing gas components: {', '.join(missing_components)}",
                    metadata={"available_components": list(gas_data.keys())}
                )
            
            # Check tolerance (±5%)
            if total_gas == 0:
                return self._create_output(
                    CheckResult.REVIEW,
                    "Total gas is zero, cannot calculate percentage difference"
                )
            
            percentage_diff = abs((component_sum - total_gas) / total_gas) * 100
            tolerance = 5.0
            
            if percentage_diff <= tolerance:
                return self._create_output(
                    CheckResult.PASS,
                    f"Gas components reconcile within tolerance ({percentage_diff:.2f}% ≤ {tolerance}%)",
                    metadata={
                        "total_gas": total_gas,
                        "component_sum": component_sum,
                        "percentage_diff": percentage_diff,
                        "tolerance": tolerance
                    }
                )
            else:
                return self._create_output(
                    CheckResult.FAIL,
                    f"Gas components do not reconcile within tolerance ({percentage_diff:.2f}% > {tolerance}%)",
                    metadata={
                        "total_gas": total_gas,
                        "component_sum": component_sum,
                        "percentage_diff": percentage_diff,
                        "tolerance": tolerance,
                        "components": gas_data
                    }
                )
            
        except Exception as e:
            return self._create_output(
                CheckResult.FAIL,
                f"Gas reconciliation check failed with error: {str(e)}"
            )
