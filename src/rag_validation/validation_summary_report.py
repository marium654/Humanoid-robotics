"""
Validation Summary Report Generator for RAG Pipeline

This module generates comprehensive validation summary reports
confirming pipeline readiness for the next phase (Spec 3: Agent Construction).
"""
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List

from .test_runner import TestRunner
from .error_logger import error_logger


class ValidationSummaryReport:
    """
    A class to generate comprehensive validation summary reports
    """

    def __init__(self, test_runner: TestRunner):
        self.test_runner = test_runner
        self.logger = logging.getLogger(__name__)

    def generate_summary_report(self, query_limit: int = None) -> Dict[str, Any]:
        """
        Generate a comprehensive validation summary report

        Args:
            query_limit: Limit number of queries to test (default: None for all)

        Returns:
            Dictionary containing the validation summary report
        """
        # Run all tests
        all_test_results = self.test_runner.run_all_tests(query_limit=query_limit)

        # Get error summary
        error_summary = error_logger.get_error_summary()

        # Calculate overall readiness
        overall_readiness = self._calculate_overall_readiness(all_test_results, error_summary)

        # Generate report
        report = {
            "report_id": f"validation_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "generated_at": datetime.now().isoformat(),
            "pipeline_phase": "Spec 2: RAG Retrieval Validation",
            "next_phase": "Spec 3: Agent Construction",
            "readiness_status": overall_readiness["status"],
            "readiness_confidence": overall_readiness["confidence"],
            "readiness_reason": overall_readiness["reason"],

            "validation_results": {
                "accuracy": all_test_results.get("accuracy", {}),
                "performance": all_test_results.get("performance", {}),
                "metadata": all_test_results.get("metadata", {})
            },

            "error_summary": error_summary,
            "has_critical_errors": error_logger.has_critical_errors(),

            "success_criteria": {
                "retrieval_accuracy_met": all_test_results.get("accuracy", {}).get("pass_rate", 0) >= 0.95,
                "performance_latency_met": all_test_results.get("performance", {}).get("pass_rate", 0) >= 0.95,
                "metadata_integrity_met": all_test_results.get("metadata", {}).get("metrics", {}).get("metadata_integrity_score", 0) >= 1.0,
                "no_critical_errors": not error_logger.has_critical_errors()
            },

            "recommendations": self._generate_recommendations(all_test_results, error_summary)
        }

        return report

    def _calculate_overall_readiness(self, test_results: Dict[str, Any], error_summary: Dict[str, int]) -> Dict[str, Any]:
        """
        Calculate overall readiness based on test results and errors

        Args:
            test_results: Results from all validation tests
            error_summary: Summary of logged errors

        Returns:
            Dictionary with readiness status, confidence, and reason
        """
        # Check if all success criteria are met
        accuracy_met = test_results.get("accuracy", {}).get("pass_rate", 0) >= 0.95
        performance_met = test_results.get("performance", {}).get("pass_rate", 0) >= 0.95
        metadata_met = test_results.get("metadata", {}).get("metrics", {}).get("metadata_integrity_score", 0) >= 1.0
        no_critical_errors = not error_logger.has_critical_errors()

        # Calculate readiness score
        readiness_score = sum([
            accuracy_met,
            performance_met,
            metadata_met,
            no_critical_errors
        ])

        # Determine status based on readiness score
        if readiness_score == 4:  # All criteria met
            status = "READY"
            confidence = 0.95
            reason = "All validation criteria met with no critical errors"
        elif readiness_score >= 3:  # 3 out of 4 criteria met
            status = "READY_WITH_CAUTION"
            confidence = 0.80
            reason = "Most validation criteria met, but some minor issues detected"
        elif readiness_score >= 2:  # 2 out of 4 criteria met
            status = "NOT_READY"
            confidence = 0.50
            reason = "Significant validation criteria not met"
        else:  # Less than 2 criteria met
            status = "NOT_READY"
            confidence = 0.20
            reason = "Major validation criteria not met"

        return {
            "status": status,
            "confidence": confidence,
            "reason": reason
        }

    def _generate_recommendations(self, test_results: Dict[str, Any], error_summary: Dict[str, int]) -> List[str]:
        """
        Generate recommendations based on test results and errors

        Args:
            test_results: Results from all validation tests
            error_summary: Summary of logged errors

        Returns:
            List of recommendations
        """
        recommendations = []

        # Accuracy recommendations
        accuracy_results = test_results.get("accuracy", {})
        if accuracy_results.get("pass_rate", 0) < 0.95:
            recommendations.append(
                f"Accuracy needs improvement: Current pass rate is {accuracy_results.get('pass_rate', 0):.2%}, "
                f"target is 95%. Consider reviewing embedding quality or similarity search parameters."
            )

        # Performance recommendations
        performance_results = test_results.get("performance", {})
        if performance_results.get("pass_rate", 0) < 0.95:
            avg_latency = performance_results.get("metrics", {}).get("avg_latency_ms", 0)
            recommendations.append(
                f"Performance needs optimization: Current pass rate is {performance_results.get('pass_rate', 0):.2%}, "
                f"average latency is {avg_latency:.2f}ms, target is <200ms for 95% of queries."
            )

        # Metadata recommendations
        metadata_results = test_results.get("metadata", {})
        metadata_score = metadata_results.get("metrics", {}).get("metadata_integrity_score", 0)
        if metadata_score < 1.0:
            recommendations.append(
                f"Metadata integrity needs attention: Current score is {metadata_score:.2%}, "
                f"target is 100%. Check for missing or malformed metadata in vector store."
            )

        # Error-based recommendations
        if error_summary:
            total_errors = sum(error_summary.values())
            if total_errors > 0:
                recommendations.append(
                    f"Address {total_errors} validation errors before proceeding. "
                    f"Review error logs for specific issues to fix."
                )

        # Default recommendation if no specific issues
        if not recommendations:
            recommendations.append(
                "Pipeline is ready for Spec 3: Agent Construction. All validation criteria met."
            )

        return recommendations

    def save_report(self, report: Dict[str, Any], output_path: str = None) -> str:
        """
        Save the validation report to a file

        Args:
            report: The validation report to save
            output_path: Path to save the report (default: auto-generated path)

        Returns:
            Path where the report was saved
        """
        if output_path is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_path = f"reports/validation_summary_{timestamp}.json"

        # Create directory if it doesn't exist
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)

        # Save report
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)

        self.logger.info(f"Validation summary report saved to {output_path}")
        return output_path

    def generate_pipeline_readiness_confirmation(self, query_limit: int = None) -> Dict[str, Any]:
        """
        Generate a specific report confirming pipeline readiness for Spec 3

        Args:
            query_limit: Limit number of queries to test (default: None for all)

        Returns:
            Dictionary containing pipeline readiness confirmation
        """
        report = self.generate_summary_report(query_limit=query_limit)

        # Create specific readiness confirmation
        readiness_confirmation = {
            "confirmation_id": f"readiness_confirmation_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "confirmed_at": datetime.now().isoformat(),
            "pipeline_phase": "Spec 2: RAG Retrieval Validation",
            "next_phase": "Spec 3: Agent Construction",
            "is_ready_for_next_phase": report["readiness_status"] == "READY",
            "readiness_status": report["readiness_status"],
            "confidence_level": report["readiness_confidence"],
            "validation_summary": {
                "accuracy_score": report["validation_results"]["accuracy"].get("pass_rate", 0),
                "performance_score": report["validation_results"]["performance"].get("pass_rate", 0),
                "metadata_score": report["validation_results"]["metadata"]["metrics"].get("metadata_integrity_score", 0),
                "total_tests_run": sum([
                    report["validation_results"]["accuracy"].get("total_tests", 0),
                    report["validation_results"]["performance"].get("total_tests", 0),
                    report["validation_results"]["metadata"].get("total_tests", 0)
                ])
            },
            "critical_issues_found": report["has_critical_errors"],
            "error_count_by_type": report["error_summary"],
            "next_steps": self._determine_next_steps(report)
        }

        return readiness_confirmation

    def _determine_next_steps(self, report: Dict[str, Any]) -> List[str]:
        """
        Determine next steps based on the validation report

        Args:
            report: The validation report

        Returns:
            List of recommended next steps
        """
        if report["readiness_status"] == "READY":
            return [
                "Proceed to Spec 3: Agent Construction",
                "Set up the agent development environment",
                "Begin implementing the RAG agent with validated retrieval pipeline"
            ]
        else:
            next_steps = ["Address the following issues before proceeding to Spec 3:"]

            # Add specific issues based on what failed
            accuracy_results = report["validation_results"]["accuracy"]
            performance_results = report["validation_results"]["performance"]
            metadata_results = report["validation_results"]["metadata"]

            if accuracy_results.get("pass_rate", 0) < 0.95:
                next_steps.append(f"- Improve retrieval accuracy (current: {accuracy_results.get('pass_rate', 0):.2%}, target: 95%)")

            if performance_results.get("pass_rate", 0) < 0.95:
                next_steps.append("- Optimize query performance to meet 200ms latency requirement")

            if metadata_results["metrics"].get("metadata_integrity_score", 0) < 1.0:
                next_steps.append("- Fix metadata integrity issues")

            if report["has_critical_errors"]:
                next_steps.append("- Resolve all critical errors in the error logs")

            return next_steps