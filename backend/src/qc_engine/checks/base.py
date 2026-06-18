from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from typing import Dict, Any, Optional


class CheckResult(Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    REVIEW = "REVIEW"


class CheckSeverity(Enum):
    CRITICAL = "critical"
    MAJOR = "major"
    MINOR = "minor"


@dataclass
class CheckOutput:
    check_name: str
    category: str
    weight: float
    result: CheckResult
    severity: CheckSeverity
    detail: str
    metadata: Optional[Dict[str, Any]] = None


class CheckRunner(ABC):
    """
    Abstract base class for all QC checks.
    All check implementations must inherit from this class and implement the run method.
    """
    
    def __init__(self, weight: float, severity: CheckSeverity):
        self.weight = weight
        self.severity = severity
    
    @abstractmethod
    def get_check_name(self) -> str:
        """Return the name of this check."""
        pass
    
    @abstractmethod
    def get_category(self) -> str:
        """Return the category of this check (e.g., 'well_info', 'las_validation')."""
        pass
    
    @abstractmethod
    async def run(self, data: Dict[str, Any]) -> CheckOutput:
        """
        Execute the check with the provided data.
        
        Args:
            data: Dictionary containing parsed file data and metadata.
                  Expected structure depends on the specific check implementation.
        
        Returns:
            CheckOutput with the check result, severity, and detailed information.
        
        Raises:
            Exception: Check implementations should handle their own errors and return
                      a FAIL result with appropriate detail rather than raising exceptions.
                      This ensures per-check error isolation.
        """
        pass
    
    def _create_output(
        self,
        result: CheckResult,
        detail: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> CheckOutput:
        """Helper method to create a CheckOutput instance."""
        return CheckOutput(
            check_name=self.get_check_name(),
            category=self.get_category(),
            weight=self.weight,
            result=result,
            severity=self.severity,
            detail=detail,
            metadata=metadata or {}
        )
