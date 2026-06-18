from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict
from enum import Enum
import asyncio
import traceback
from src.core.config import settings
from src.qc_engine.checks.base import CheckRunner, CheckOutput, CheckResult, CheckSeverity
from src.qc_engine.checks.well_info import WellInfoConsistencyCheck
from src.qc_engine.checks.depth_alignment import DepthRangeAlignmentCheck
from src.qc_engine.checks.date_consistency import DateConsistencyCheck
from src.qc_engine.checks.gas_reconciliation import GasReconciliationCheck
from src.qc_engine.checks.las_required_curves import LasRequiredCurvesCheck
from src.qc_engine.checks.drilling_params import DrillingParamAnomalyCheck
from src.qc_engine.checks.las_null_values import LasNullValueCheck
from src.qc_engine.checks.las_flatline import LasFlatlineDetectionCheck
from src.qc_engine.checks.header_footer import HeaderFooterCompletenessCheck
from src.qc_engine.checks.section_completeness import SectionCompletenessCheck
from src.qc_engine.checks.las_unit_consistency import LasUnitConsistencyCheck
from src.qc_engine.checks.mnemonic_aliases import MnemonicAliasCheck
from src.qc_engine.checks.mathematical_validation import MathematicalValidationCheck
from src.qc_engine.checks.grammar_spelling import GrammarSpellingCheck
from src.qc_engine.checks.formatting import FormattingCheck
from src.qc_engine.logger import qc_logger


class Verdict(Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    REVIEW = "REVIEW"


@dataclass
class CategoryScore:
    """Score for a specific category."""
    category: str
    score: float
    total_checks: int
    passed_checks: int
    failed_checks: int
    review_checks: int
    errors: List[Dict[str, Any]]


@dataclass
class QCReport:
    report_id: str
    score: float
    verdict: Verdict
    checks: List[Dict[str, Any]]
    total_checks: int
    passed_checks: int
    failed_checks: int
    review_checks: int
    category_scores: Dict[str, CategoryScore]
    recommendations: List[Dict[str, Any]]
    metadata: Dict[str, Any]


class QCOrchestrator:
    """
    Orchestrates the execution of all QC checks and aggregates results.
    Implements weighted scoring and per-check error isolation.
    """
    
    def __init__(self):
        self.checks: List[CheckRunner] = []
        self._initialize_checks()
    
    def _initialize_checks(self):
        """Initialize all QC checks in the correct order."""
        self.checks = [
            WellInfoConsistencyCheck(),
            DepthRangeAlignmentCheck(),
            DateConsistencyCheck(),
            GasReconciliationCheck(),
            LasRequiredCurvesCheck(),
            DrillingParamAnomalyCheck(),
            LasNullValueCheck(),
            LasFlatlineDetectionCheck(),
            HeaderFooterCompletenessCheck(),
            SectionCompletenessCheck(),
            LasUnitConsistencyCheck(),
            MnemonicAliasCheck(),
            MathematicalValidationCheck(),
            GrammarSpellingCheck(),
            FormattingCheck()
        ]
    
    async def run_qc(self, data: Dict[str, Any], report_id: str) -> QCReport:
        """
        Run all QC checks on the provided data.
        
        Args:
            data: Dictionary containing parsed file data from all uploaded files
            report_id: Unique identifier for this QC report
        
        Returns:
            QCReport with aggregated results and weighted score
        """
        qc_logger.info(f"Starting QC orchestration for report {report_id}")
        results = []
        passed = 0
        failed = 0
        review = 0
        
        # Run all checks with error isolation
        for check in self.checks:
            try:
                qc_logger.log_check_start(check.get_check_name(), check.get_category())
                output = await check.run(data)
                results.append(asdict(output))
                
                errors_count = 0
                if output.metadata and isinstance(output.metadata, dict):
                    errors_count = len(output.metadata.get("errors", [])) + len(output.metadata.get("issues", []))
                
                qc_logger.log_check_complete(
                    check.get_check_name(),
                    output.result.value,
                    0.0,  # Individual check score not calculated
                    errors_count
                )
                
                if output.result == CheckResult.PASS:
                    passed += 1
                elif output.result == CheckResult.FAIL:
                    failed += 1
                else:
                    review += 1
                    
            except Exception as e:
                # Per-check error isolation - one failure doesn't abort the run
                qc_logger.log_check_error(check.get_check_name(), str(e))
                error_output = CheckOutput(
                    check_name=check.get_check_name(),
                    category=check.get_category(),
                    weight=check.weight,
                    result=CheckResult.FAIL,
                    severity=check.severity,
                    detail=f"Check execution failed: {str(e)}",
                    metadata={"error": str(e), "traceback": traceback.format_exc()}
                )
                results.append(asdict(error_output))
                failed += 1
        
        # Calculate weighted score
        score = self._calculate_weighted_score(results)
        
        # Calculate category-wise scores
        category_scores = self._calculate_category_scores(results)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(results, category_scores)
        
        # Determine verdict based on score
        verdict = self._determine_verdict(score)
        
        qc_logger.info(f"QC orchestration completed for report {report_id}", {
            "score": score,
            "verdict": verdict.value,
            "total_checks": len(results),
            "passed": passed,
            "failed": failed,
            "review": review
        })
        
        return QCReport(
            report_id=report_id,
            score=score,
            verdict=verdict,
            checks=results,
            total_checks=len(results),
            passed_checks=passed,
            failed_checks=failed,
            review_checks=review,
            category_scores=category_scores,
            recommendations=recommendations,
            metadata={
                "pass_threshold": settings.QC_PASS_THRESHOLD,
                "review_threshold": settings.QC_REVIEW_THRESHOLD
            }
        )
    
    def _calculate_weighted_score(self, results: List[Dict[str, Any]]) -> float:
        """
        Calculate weighted score using the formula:
        Σ(weight × pass_flag) / Σ(weights) × 100
        """
        total_weight = 0.0
        weighted_sum = 0.0
        
        for result in results:
            weight = result.get("weight", 0)
            result_status = result.get("result", CheckResult.FAIL.value)
            
            total_weight += weight
            
            # Only PASS results contribute to the score
            if result_status == CheckResult.PASS.value:
                weighted_sum += weight
        
        if total_weight == 0:
            return 0.0
        
        score = (weighted_sum / total_weight) * 100
        return round(score, 2)
    
    def _determine_verdict(self, score: float) -> Verdict:
        """
        Determine verdict based on score thresholds:
        - PASS ≥ 85
        - REVIEW ≥ 60
        - FAIL < 60
        """
        if score >= settings.QC_PASS_THRESHOLD:
            return Verdict.PASS
        elif score >= settings.QC_REVIEW_THRESHOLD:
            return Verdict.REVIEW
        else:
            return Verdict.FAIL
    
    def _calculate_category_scores(self, results: List[Dict[str, Any]]) -> Dict[str, CategoryScore]:
        """
        Calculate scores for each category.
        Categories include: grammar, spelling, formatting, mathematical, technical, well_info, las_validation
        """
        category_scores = {}
        
        # Group results by category
        results_by_category = {}
        for result in results:
            category = result.get("category", "general")
            if category not in results_by_category:
                results_by_category[category] = []
            results_by_category[category].append(result)
        
        # Calculate score for each category
        for category, category_results in results_by_category.items():
            total_weight = 0.0
            weighted_sum = 0.0
            passed = 0
            failed = 0
            review = 0
            errors = []
            
            for result in category_results:
                weight = result.get("weight", 0)
                result_status = result.get("result", CheckResult.FAIL.value)
                
                total_weight += weight
                
                if result_status == CheckResult.PASS.value:
                    weighted_sum += weight
                    passed += 1
                elif result_status == CheckResult.FAIL.value:
                    failed += 1
                    # Extract errors from metadata
                    metadata = result.get("metadata", {})
                    if isinstance(metadata, dict):
                        if "errors" in metadata:
                            errors.extend(metadata["errors"])
                        if "issues" in metadata:
                            errors.extend(metadata["issues"])
                else:
                    review += 1
            
            # Calculate category score
            if total_weight == 0:
                score = 0.0
            else:
                score = (weighted_sum / total_weight) * 100
                score = round(score, 2)
            
            category_scores[category] = CategoryScore(
                category=category,
                score=score,
                total_checks=len(category_results),
                passed_checks=passed,
                failed_checks=failed,
                review_checks=review,
                errors=errors[:50]  # Limit to first 50 errors
            )
        
        # Ensure all major categories are present even if no checks ran
        default_categories = ["content_validation", "formatting", "well_info", "las_validation", "technical"]
        for category in default_categories:
            if category not in category_scores:
                category_scores[category] = CategoryScore(
                    category=category,
                    score=100.0,  # Default to perfect if no checks
                    total_checks=0,
                    passed_checks=0,
                    failed_checks=0,
                    review_checks=0,
                    errors=[]
                )
        
        return category_scores
    
    def _generate_recommendations(self, results: List[Dict[str, Any]], category_scores: Dict[str, CategoryScore]) -> List[Dict[str, Any]]:
        """
        Generate AI-powered recommendations based on check results and category scores.
        Recommendations include severity levels and actionable suggestions.
        """
        recommendations = []
        
        # Analyze category scores
        for category, score_data in category_scores.items():
            if score_data.score < 60:
                severity = "critical"
                priority = 1
            elif score_data.score < 85:
                severity = "high"
                priority = 2
            else:
                severity = "low"
                priority = 3
            
            if score_data.failed_checks > 0:
                recommendation = {
                    "category": category,
                    "severity": severity,
                    "priority": priority,
                    "score": score_data.score,
                    "message": self._get_category_recommendation(category, score_data),
                    "error_count": len(score_data.errors),
                    "suggested_actions": self._get_category_actions(category)
                }
                recommendations.append(recommendation)
        
        # Sort by priority
        recommendations.sort(key=lambda x: x["priority"])
        
        return recommendations
    
    def _get_category_recommendation(self, category: str, score_data: CategoryScore) -> str:
        """Get recommendation message for a specific category."""
        category_messages = {
            "content_validation": f"Grammar and spelling issues detected. {score_data.failed_checks} checks failed. Review text for language errors.",
            "formatting": f"Formatting inconsistencies found. {score_data.failed_checks} checks failed. Standardize document formatting.",
            "well_info": f"Well information inconsistencies detected. {score_data.failed_checks} checks failed. Verify well data accuracy.",
            "las_validation": f"LAS file validation issues. {score_data.failed_checks} checks failed. Review log data quality.",
            "technical": f"Technical content issues detected. {score_data.failed_checks} checks failed. Review technical accuracy.",
            "general": "General quality issues detected. Review document comprehensively."
        }
        
        return category_messages.get(category, f"Issues detected in {category}. Review and correct.")
    
    def _get_category_actions(self, category: str) -> List[str]:
        """Get suggested actions for a specific category."""
        category_actions = {
            "content_validation": [
                "Run spell check on entire document",
                "Review grammar using language tools",
                "Check for common writing errors",
                "Verify technical terminology"
            ],
            "formatting": [
                "Standardize date formats",
                "Ensure consistent number formatting",
                "Check spacing and alignment",
                "Verify table formatting",
                "Review header/footer consistency"
            ],
            "well_info": [
                "Verify UWI/API numbers",
                "Check well name spelling",
                "Confirm operator information",
                "Validate depth ranges",
                "Review date consistency"
            ],
            "las_validation": [
                "Check for null values",
                "Verify required curves exist",
                "Validate unit consistency",
                "Check for flatline data",
                "Review curve mnemonics"
            ],
            "technical": [
                "Verify mathematical calculations",
                "Check technical terminology",
                "Review data consistency",
                "Validate technical parameters"
            ],
            "general": [
                "Review document comprehensively",
                "Cross-check all data fields",
                "Validate all calculations",
                "Ensure consistency throughout"
            ]
        }
        
        return category_actions.get(category, ["Review and correct identified issues"])
    
    def get_check_summary(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate a summary of check results by category and severity.
        """
        summary = {
            "by_category": {},
            "by_severity": {},
            "critical_failures": [],
            "major_failures": [],
            "minor_failures": []
        }
        
        for result in results:
            category = result.get("category", "unknown")
            severity = result.get("severity", CheckSeverity.MINOR.value)
            result_status = result.get("result", CheckResult.FAIL.value)
            
            # By category
            if category not in summary["by_category"]:
                summary["by_category"][category] = {
                    "total": 0,
                    "passed": 0,
                    "failed": 0,
                    "review": 0
                }
            
            summary["by_category"][category]["total"] += 1
            if result_status == CheckResult.PASS.value:
                summary["by_category"][category]["passed"] += 1
            elif result_status == CheckResult.FAIL.value:
                summary["by_category"][category]["failed"] += 1
            else:
                summary["by_category"][category]["review"] += 1
            
            # By severity
            if severity not in summary["by_severity"]:
                summary["by_severity"][severity] = {
                    "total": 0,
                    "passed": 0,
                    "failed": 0,
                    "review": 0
                }
            
            summary["by_severity"][severity]["total"] += 1
            if result_status == CheckResult.PASS.value:
                summary["by_severity"][severity]["passed"] += 1
            elif result_status == CheckResult.FAIL.value:
                summary["by_severity"][severity]["failed"] += 1
            else:
                summary["by_severity"][severity]["review"] += 1
            
            # Track failures by severity
            if result_status == CheckResult.FAIL.value:
                failure_info = {
                    "check_name": result.get("check_name"),
                    "detail": result.get("detail"),
                    "severity": severity
                }
                
                if severity == CheckSeverity.CRITICAL.value:
                    summary["critical_failures"].append(failure_info)
                elif severity == CheckSeverity.MAJOR.value:
                    summary["major_failures"].append(failure_info)
                else:
                    summary["minor_failures"].append(failure_info)
        
        return summary


async def run_qc_orchestration(data: Dict[str, Any], report_id: str) -> QCReport:
    """
    Main entry point for QC orchestration.
    
    Args:
        data: Dictionary containing parsed file data from all uploaded files
        report_id: Unique identifier for this QC report
    
    Returns:
        QCReport with aggregated results
    """
    orchestrator = QCOrchestrator()
    return await orchestrator.run_qc(data, report_id)
