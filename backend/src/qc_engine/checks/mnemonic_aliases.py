from typing import Dict, Any, Optional, Dict as TypingDict
from .base import CheckRunner, CheckOutput, CheckResult, CheckSeverity


class MnemonicAliasCheck(CheckRunner):
    """
    Check that known LAS mnemonic aliases are mapped to canonical curve names before validation.
    Minor check with weight 4.
    """
    
    def __init__(self):
        super().__init__(weight=4.0, severity=CheckSeverity.MINOR)
    
    def get_check_name(self) -> str:
        return "mnemonic_alias_check"
    
    def get_category(self) -> str:
        return "las_validation"
    
    # Common mnemonic aliases mapping to canonical names
    ALIAS_REGISTRY = {
        # Depth
        "DEPTH": "DEPT",
        "DEPT": "DEPT",
        
        # Gamma Ray
        "GR": "GR",
        "GAMMA": "GR",
        "GAMMA_RAY": "GR",
        
        # Bulk Density
        "RHOB": "RHOB",
        "RHOB_Z": "RHOB",
        "DEN": "RHOB",
        "DENSITY": "RHOB",
        
        # Neutron Porosity
        "NPHI": "NPHI",
        "NPOR": "NPHI",
        "NEUT": "NPHI",
        "NEUTRON": "NPHI",
        
        # Sonic/Delta-T
        "DT": "DT",
        "AC": "DT",
        "SONIC": "DT",
        "DELTA_T": "DT",
        
        # Resistivity
        "RES": "RES",
        "RESISTIVITY": "RES",
        "RT": "RES",
        "RD": "RES",
        "RS": "RES",
        
        # Caliper
        "CAL": "CAL",
        "CALIPER": "CAL",
        "C1": "CAL",
        "C2": "CAL",
        
        # Spontaneous Potential
        "SP": "SP",
        "SPONTANEOUS_POTENTIAL": "SP",
    }
    
    def _extract_curves(self, file_data: Optional[Dict]) -> Optional[list]:
        """Extract curve mnemonics from LAS file."""
        if not file_data or not isinstance(file_data, dict):
            return None
        
        curves = file_data.get("curves")
        if curves and isinstance(curves, list):
            return curves
        
        return None
    
    async def run(self, data: Dict[str, Any]) -> CheckOutput:
        """
        Check mnemonic alias mapping.
        
        Expected data structure:
        {
            "las": {
                "curves": ["DEPT", "GR", "RHOB", "NPHI", "DT", ...],
                "canonical_curves": ["DEPT", "GR", "RHOB", "NPHI", "DT", ...]
            }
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
            
            # Check if aliases are properly mapped
            original_curves = [str(c).upper() for c in curves]
            canonical_curves = data.get("canonical_curves", [])
            
            if not canonical_curves:
                # If no canonical mapping provided, check if curves need mapping
                unmapped_aliases = []
                for curve in original_curves:
                    if curve in self.ALIAS_REGISTRY and self.ALIAS_REGISTRY[curve] != curve:
                        unmapped_aliases.append({
                            "alias": curve,
                            "canonical": self.ALIAS_REGISTRY[curve]
                        })
                
                if unmapped_aliases:
                    return self._create_output(
                        CheckResult.REVIEW,
                        f"Found {len(unmapped_aliases)} curve(s) that could be mapped to canonical names",
                        metadata={
                            "unmapped_aliases": unmapped_aliases,
                            "alias_registry": self.ALIAS_REGISTRY
                        }
                    )
                
                return self._create_output(
                    CheckResult.PASS,
                    f"No alias mapping required for {len(original_curves)} curve(s)",
                    metadata={
                        "curves": original_curves
                    }
                )
            
            # Verify canonical mapping is correct
            mapping_errors = []
            for i, (original, canonical) in enumerate(zip(original_curves, canonical_curves)):
                expected_canonical = self.ALIAS_REGISTRY.get(original, original)
                if canonical.upper() != expected_canonical.upper():
                    mapping_errors.append({
                        "index": i,
                        "original": original,
                        "canonical": canonical,
                        "expected": expected_canonical
                    })
            
            if mapping_errors:
                return self._create_output(
                    CheckResult.FAIL,
                    f"Found {len(mapping_errors)} incorrect canonical mapping(s)",
                    metadata={
                        "mapping_errors": mapping_errors,
                        "alias_registry": self.ALIAS_REGISTRY
                    }
                )
            
            return self._create_output(
                CheckResult.PASS,
                f"All {len(original_curves)} curve(s) correctly mapped to canonical names",
                metadata={
                    "original_curves": original_curves,
                    "canonical_curves": canonical_curves
                }
            )
            
        except Exception as e:
            return self._create_output(
                CheckResult.FAIL,
                f"Mnemonic alias check failed with error: {str(e)}"
            )
