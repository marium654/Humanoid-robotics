"""
Test Runner for RAG Pipeline Validation

This module provides the test runner class that orchestrates
the execution of all validation tests for the RAG pipeline.
"""
import json
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime

from .retrieval_validator import RetrievalValidator
from .models import ValidationTestCase
from .metrics_calculator import MetricsCalculator


class TestRunner:
    """
    A class to run various validation tests for the RAG pipeline
    """
    def __init__(self, top_k: int = 5):
        self.top_k = top_k
        self.validator = RetrievalValidator(top_k=top_k)
        self.metrics_calculator = MetricsCalculator()
        self.logger = logging.getLogger(__name__)

    def run_accuracy_tests(self, query_limit: Optional[int] = None) -> Dict[str, Any]:
        """
        Run accuracy validation tests

        Args:
            query_limit: Limit number of queries to test (default: None for all)

        Returns:
            Dictionary with test results
        """
        # Load test queries from fixtures
        fixtures_path = Path(__file__).parent.parent.parent / "tests" / "fixtures" / "test_queries.json"

        if not fixtures_path.exists():
            self.logger.warning(f"Test fixtures not found at {fixtures_path}")
            return {
                "total_tests": 0,
                "passed_tests": 0,
                "failed_tests": 0,
                "pass_rate": 0.0,
                "metrics": {}
            }

        with open(fixtures_path, 'r') as f:
            test_data = json.load(f)

        test_queries = test_data.get("test_queries", [])
        if query_limit:
            test_queries = test_queries[:query_limit]

        results = []
        for query_data in test_queries:
            try:
                # Extract query information
                query_text = query_data["text"]
                expected_chunks = query_data["expected_chunks"]

                # Perform retrieval
                retrieval_result = self.validator.validate_retrieval(
                    query_text=query_text,
                    expected_chunks=expected_chunks
                )

                # Calculate accuracy
                accuracy = self.metrics_calculator.calculate_accuracy_at_k(
                    retrieved_chunks=retrieval_result.retrieved_chunks,
                    expected_chunks=expected_chunks,
                    k=self.top_k
                )

                # Check if accuracy meets threshold (95% as per spec)
                is_pass = accuracy >= 0.95
                results.append(is_pass)

            except Exception as e:
                self.logger.error(f"Error running accuracy test for query {query_data.get('id', 'unknown')}: {str(e)}")
                results.append(False)

        # Calculate overall metrics
        total_tests = len(results)
        passed_tests = sum(results)
        pass_rate = self.metrics_calculator.calculate_pass_rate(results) if results else 0.0

        return {
            "total_tests": total_tests,
            "passed_tests": passed_tests,
            "failed_tests": total_tests - passed_tests,
            "pass_rate": pass_rate,
            "metrics": {
                "accuracy_threshold_met": pass_rate >= 0.95
            }
        }

    def run_performance_tests(self, query_limit: Optional[int] = None) -> Dict[str, Any]:
        """
        Run performance validation tests

        Args:
            query_limit: Limit number of queries to test (default: None for all)

        Returns:
            Dictionary with test results
        """
        # Load test queries from fixtures
        fixtures_path = Path(__file__).parent.parent.parent / "tests" / "fixtures" / "test_queries.json"

        if not fixtures_path.exists():
            self.logger.warning(f"Test fixtures not found at {fixtures_path}")
            return {
                "total_tests": 0,
                "passed_tests": 0,
                "failed_tests": 0,
                "pass_rate": 0.0,
                "metrics": {}
            }

        with open(fixtures_path, 'r') as f:
            test_data = json.load(f)

        test_queries = test_data.get("test_queries", [])
        if query_limit:
            test_queries = test_queries[:query_limit]

        latencies = []
        results = []
        for query_data in test_queries:
            try:
                # Extract query information
                query_text = query_data["text"]

                # Measure retrieval latency
                _, latency_ms = self.metrics_calculator.measure_function_latency(
                    self.validator.validate_retrieval,
                    query_text=query_text
                )

                latencies.append(latency_ms)

                # Check if latency meets threshold (<200ms as per spec)
                is_pass = latency_ms < 200.0
                results.append(is_pass)

            except Exception as e:
                self.logger.error(f"Error running performance test for query {query_data.get('id', 'unknown')}: {str(e)}")
                results.append(False)

        # Calculate latency metrics
        latency_metrics = self.metrics_calculator.calculate_latency_metrics(latencies) if latencies else {}

        # Calculate overall metrics
        total_tests = len(results)
        passed_tests = sum(results)
        pass_rate = self.metrics_calculator.calculate_pass_rate(results) if results else 0.0

        # Aggregate performance metrics
        performance_report = {
            "total_tests": total_tests,
            "passed_tests": passed_tests,
            "failed_tests": total_tests - passed_tests,
            "pass_rate": pass_rate,
            "metrics": {
                "avg_latency_ms": latency_metrics.get('avg_latency_ms', 0.0),
                "min_latency_ms": latency_metrics.get('min_latency_ms', 0.0),
                "max_latency_ms": latency_metrics.get('max_latency_ms', 0.0),
                "p50_latency_ms": latency_metrics.get('p50_latency_ms', 0.0),
                "p95_latency_ms": latency_metrics.get('p95_latency_ms', 0.0),
                "p99_latency_ms": latency_metrics.get('p99_latency_ms', 0.0),
                "latencies": latencies,  # Include individual latencies for detailed analysis
                "performance_threshold_met": pass_rate >= 0.95  # 95% of queries under 200ms
            }
        }

        return performance_report

    def run_metadata_tests(self, query_limit: Optional[int] = None) -> Dict[str, Any]:
        """
        Run metadata integrity validation tests

        Args:
            query_limit: Limit number of queries to test (default: None for all)

        Returns:
            Dictionary with test results
        """
        # Load test queries from fixtures
        fixtures_path = Path(__file__).parent.parent.parent / "tests" / "fixtures" / "test_queries.json"

        if not fixtures_path.exists():
            self.logger.warning(f"Test fixtures not found at {fixtures_path}")
            return {
                "total_tests": 0,
                "passed_tests": 0,
                "failed_tests": 0,
                "pass_rate": 0.0,
                "metrics": {}
            }

        with open(fixtures_path, 'r') as f:
            test_data = json.load(f)

        test_queries = test_data.get("test_queries", [])
        if query_limit:
            test_queries = test_queries[:query_limit]

        all_metadata_results = []
        results = []
        for query_data in test_queries:
            try:
                # Extract query information
                query_text = query_data["text"]

                # Perform retrieval
                retrieval_result = self.validator.validate_retrieval(query_text=query_text)

                # Validate metadata for each retrieved chunk
                metadata_validation_results = []
                for chunk in retrieval_result.retrieved_chunks:
                    # Check if chunk has required metadata fields
                    chunk_validations = {
                        "url_valid": bool(chunk.get('url', '')),
                        "chunk_index_valid": isinstance(chunk.get('chunk_index'), int) and chunk.get('chunk_index', -1) >= 0,
                        "text_content_valid": bool(chunk.get('text', '').strip())
                    }
                    metadata_validation_results.append(chunk_validations)

                all_metadata_results.extend(metadata_validation_results)

                # Calculate metadata integrity score
                integrity_score = self.metrics_calculator.calculate_metadata_integrity_score(metadata_validation_results)

                # Check if integrity score meets threshold (100% as per spec)
                is_pass = integrity_score >= 1.0
                results.append(is_pass)

            except Exception as e:
                self.logger.error(f"Error running metadata test for query {query_data.get('id', 'unknown')}: {str(e)}")
                results.append(False)

        # Calculate overall metrics
        total_tests = len(results)
        passed_tests = sum(results)
        pass_rate = self.metrics_calculator.calculate_pass_rate(results) if results else 0.0

        # Calculate metadata integrity metrics
        integrity_score = self.metrics_calculator.calculate_metadata_integrity_score(all_metadata_results) if all_metadata_results else 1.0

        return {
            "total_tests": total_tests,
            "passed_tests": passed_tests,
            "failed_tests": total_tests - passed_tests,
            "pass_rate": pass_rate,
            "metrics": {
                "metadata_integrity_score": integrity_score,
                "metadata_threshold_met": integrity_score >= 1.0
            }
        }

    def generate_performance_report(self, results: Dict[str, Any]) -> str:
        """
        Generate a formatted performance report from test results

        Args:
            results: Performance test results dictionary

        Returns:
            Formatted performance report string
        """
        if not results or 'metrics' not in results:
            return "No performance data available"

        metrics = results['metrics']
        report_lines = [
            "PERFORMANCE VALIDATION REPORT",
            "=" * 40,
            f"Total Tests Run: {results.get('total_tests', 0)}",
            f"Passed Tests: {results.get('passed_tests', 0)}",
            f"Failed Tests: {results.get('failed_tests', 0)}",
            f"Pass Rate: {results.get('pass_rate', 0):.2%}",
            "",
            "LATENCY METRICS:",
            f"  Average Latency: {metrics.get('avg_latency_ms', 0):.2f} ms",
            f"  Minimum Latency: {metrics.get('min_latency_ms', 0):.2f} ms",
            f"  Maximum Latency: {metrics.get('max_latency_ms', 0):.2f} ms",
            f"  Median (P50) Latency: {metrics.get('p50_latency_ms', 0):.2f} ms",
            f"  P95 Latency: {metrics.get('p95_latency_ms', 0):.2f} ms",
            f"  P99 Latency: {metrics.get('p99_latency_ms', 0):.2f} ms",
            "",
            f"Performance Threshold Met: {'YES' if metrics.get('performance_threshold_met', False) else 'NO'}"
        ]

        return "\n".join(report_lines)

    def run_all_tests(self, query_limit: Optional[int] = None) -> Dict[str, Dict[str, Any]]:
        """
        Run all validation tests (accuracy, performance, metadata)

        Args:
            query_limit: Limit number of queries to test (default: None for all)

        Returns:
            Dictionary with results for each test category
        """
        results = {}

        # Run accuracy tests
        results['accuracy'] = self.run_accuracy_tests(query_limit=query_limit)

        # Run performance tests
        results['performance'] = self.run_performance_tests(query_limit=query_limit)

        # Run metadata tests
        results['metadata'] = self.run_metadata_tests(query_limit=query_limit)

        return results