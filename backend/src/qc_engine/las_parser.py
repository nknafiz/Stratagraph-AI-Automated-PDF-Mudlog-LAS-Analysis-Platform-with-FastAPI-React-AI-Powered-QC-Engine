from typing import Dict, Any, Optional, List
import lasio
from src.core.config import settings


class LASParser:
    """
    Parse LAS files and extract curve data, units, and metadata.
    Uses lasio library for LAS file parsing.
    """
    
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.las = None
    
    async def __aenter__(self):
        self.las = lasio.read(self.file_path)
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.las:
            self.las.close()
    
    def parse(self) -> Dict[str, Any]:
        """Parse LAS file and extract all relevant data."""
        data = {
            "uwi": None,
            "well_name": None,
            "operator": None,
            "curves": [],
            "curve_units": {},
            "curve_data": {},
            "null_value": settings.LAS_NULL_VALUE,
            "start_depth": None,
            "end_depth": None,
            "step": None
        }
        
        # Extract well information from header
        data["uwi"] = self._get_header_value("UWI") or self._get_header_value("API")
        data["well_name"] = self._get_header_value("WELL") or self._get_header_value("STRT")
        data["operator"] = self._get_header_value("COMP") or self._get_header_value("OPERATOR")
        
        # Extract curve mnemonics and units
        for curve in self.las.curves:
            data["curves"].append(curve.mnemonic)
            data["curve_units"][curve.mnemonic] = curve.unit
        
        # Extract curve data
        for curve in self.las.curves:
            data["curve_data"][curve.mnemonic] = list(curve.data)
        
        # Extract depth information
        if len(self.las.curves) > 0:
            depth_curve = self.las.curves[0]  # Usually first curve is depth
            if depth_curve.data and len(depth_curve.data) > 0:
                data["start_depth"] = float(depth_curve.data[0])
                data["end_depth"] = float(depth_curve.data[-1])
                
                # Calculate step if possible
                if len(depth_curve.data) > 1:
                    data["step"] = float(depth_curve.data[1] - depth_curve.data[0])
        
        return data
    
    def _get_header_value(self, key: str) -> Optional[str]:
        """Get value from LAS header by key."""
        # Try to find in various header sections
        for section in [self.las.header, self.las.well, self.las.params]:
            if hasattr(section, 'items'):
                for item in section:
                    if hasattr(item, 'mnemonic') and item.mnemonic.upper() == key.upper():
                        return str(item.value)
                    elif isinstance(item, dict) and key.upper() in item:
                        return str(item[key.upper()])
        
        return None
    
    def check_null_values(self, curve_name: str) -> List[int]:
        """
        Check for null values in a specific curve.
        Returns list of indices where null values occur.
        """
        if curve_name not in self.las.curves:
            return []
        
        curve = self.las.curves[curve_name]
        null_indices = []
        null_value = settings.LAS_NULL_VALUE
        
        for i, value in enumerate(curve.data):
            if value == null_value:
                null_indices.append(i)
        
        return null_indices
    
    def detect_flatline(self, curve_name: str, threshold: int = 50) -> Optional[Dict[str, Any]]:
        """
        Detect flatline in a specific curve.
        Returns dict with flatline info if found, None otherwise.
        """
        if curve_name not in self.las.curves:
            return None
        
        curve = self.las.curves[curve_name]
        data = curve.data
        
        if len(data) < threshold:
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
        
        if max_consecutive >= threshold:
            return {
                "curve": curve_name,
                "start_index": flatline_start,
                "length": max_consecutive,
                "value": flatline_value,
                "total_points": len(data)
            }
        
        return None
    
    def get_curve_statistics(self, curve_name: str) -> Optional[Dict[str, float]]:
        """Get basic statistics for a curve."""
        if curve_name not in self.las.curves:
            return None
        
        curve = self.las.curves[curve_name]
        data = [v for v in curve.data if v != settings.LAS_NULL_VALUE]
        
        if not data:
            return None
        
        return {
            "min": min(data),
            "max": max(data),
            "mean": sum(data) / len(data),
            "count": len(data),
            "null_count": len(curve.data) - len(data)
        }


async def parse_las_file(file_path: str) -> Dict[str, Any]:
    """
    Main entry point for LAS file parsing.
    
    Args:
        file_path: Path to LAS file
    
    Returns:
        Parsed LAS data dictionary
    """
    async with LASParser(file_path) as parser:
        return parser.parse()


def apply_mnemonic_aliases(curves: List[str]) -> List[str]:
    """
    Apply mnemonic alias mapping to curve names.
    
    Args:
        curves: List of original curve mnemonics
    
    Returns:
        List of canonical curve names
    """
    from src.qc_engine.checks.mnemonic_aliases import MnemonicAliasCheck
    
    alias_check = MnemonicAliasCheck()
    canonical_curves = []
    
    for curve in curves:
        canonical = alias_check.ALIAS_REGISTRY.get(curve.upper(), curve)
        canonical_curves.append(canonical)
    
    return canonical_curves
