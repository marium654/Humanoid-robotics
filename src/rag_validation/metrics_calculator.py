"""
Metrics Calculator for RAG Pipeline Validation

This module provides functions to calculate various metrics for
evaluating the quality and performance of the RAG pipeline.
"""
from typing import List, Dict, Any, Optional
import numpy as np
from scipy.stats import scoreatpercentile
import time
from datetime import datetime


class MetricsCalculator:
    """
    A class to calculate various validation metrics for RAG pipeline
    """

    @staticmethod
    def calculate_accuracy_at_k(retrieved_chunks: List[str], expected_chunks: List[str], k: int = 5) -> float:
        """
        Calculate accuracy at K (top-k accuracy)

        Args:
            retrieved_chunks: List of chunk IDs retrieved by the system
            expected_chunks: List of expected chunk IDs that should be retrieved
            k: The number of top results to consider

        Returns:
            Accuracy score between 0 and 1
        """
        if not expected_chunks:
            return 1.0  # If no expected chunks, accuracy is 100%

        # Take only top-k retrieved chunks
        top_k_retrieved = retrieved_chunks[:k] if len(retrieved_chunks) >= k else retrieved_chunks

        # Calculate intersection between retrieved and expected
        retrieved_set = set(top_k_retrieved)
        expected_set = set(expected_chunks)

        # Calculate accuracy as the ratio of correctly retrieved chunks
        correct_retrievals = retrieved_set.intersection(expected_set)
        accuracy = len(correct_retrievals) / len(expected_chunks) if expected_chunks else 0.0

        return min(accuracy, 1.0)  # Ensure accuracy doesn't exceed 1.0

    @staticmethod
    def calculate_precision_at_k(retrieved_chunks: List[str], expected_chunks: List[str], k: int = 5) -> float:
        """
        Calculate precision at K

        Args:
            retrieved_chunks: List of chunk IDs retrieved by the system
            expected_chunks: List of expected chunk IDs that should be retrieved
            k: The number of top results to consider

        Returns:
            Precision score between 0 and 1
        """
        if not retrieved_chunks or k <= 0:
            return 0.0

        # Take only top-k retrieved chunks
        top_k_retrieved = retrieved_chunks[:k] if len(retrieved_chunks) >= k else retrieved_chunks

        # Calculate intersection between retrieved and expected
        retrieved_set = set(top_k_retrieved)
        expected_set = set(expected_chunks)

        # Calculate precision as ratio of relevant items among retrieved
        relevant_retrieved = retrieved_set.intersection(expected_set)
        precision = len(relevant_retrieved) / len(top_k_retrieved)

        return precision

    @staticmethod
    def calculate_recall_at_k(retrieved_chunks: List[str], expected_chunks: List[str], k: int = 5) -> float:
        """
        Calculate recall at K

        Args:
            retrieved_chunks: List of chunk IDs retrieved by the system
            expected_chunks: List of expected chunk IDs that should be retrieved
            k: The number of top results to consider

        Returns:
            Recall score between 0 and 1
        """
        if not expected_chunks:
            return 1.0  # If no expected chunks, recall is 100%

        # Take only top-k retrieved chunks
        top_k_retrieved = retrieved_chunks[:k] if len(retrieved_chunks) >= k else retrieved_chunks

        # Calculate intersection between retrieved and expected
        retrieved_set = set(top_k_retrieved)
        expected_set = set(expected_chunks)

        # Calculate recall as ratio of relevant items retrieved among all relevant
        relevant_retrieved = retrieved_set.intersection(expected_set)
        recall = len(relevant_retrieved) / len(expected_set)

        return min(recall, 1.0)  # Ensure recall doesn't exceed 1.0

    @staticmethod
    def calculate_f1_score(precision: float, recall: float) -> float:
        """
        Calculate F1 score from precision and recall

        Args:
            precision: Precision score
            recall: Recall score

        Returns:
            F1 score between 0 and 1
        """
        if precision + recall == 0:
            return 0.0
        return 2 * (precision * recall) / (precision + recall)

    @staticmethod
    def calculate_latency_metrics(latencies: List[float]) -> Dict[str, float]:
        """
        Calculate various latency metrics

        Args:
            latencies: List of latency measurements in milliseconds

        Returns:
            Dictionary with various latency metrics
        """
        if not latencies:
            return {
                'avg_latency_ms': 0.0,
                'min_latency_ms': 0.0,
                'max_latency_ms': 0.0,
                'p50_latency_ms': 0.0,
                'p95_latency_ms': 0.0,
                'p99_latency_ms': 0.0
            }

        latencies_np = np.array(latencies)

        return {
            'avg_latency_ms': float(np.mean(latencies_np)),
            'min_latency_ms': float(np.min(latencies_np)),
            'max_latency_ms': float(np.max(latencies_np)),
            'p50_latency_ms': float(np.percentile(latencies_np, 50)),
            'p95_latency_ms': float(np.percentile(latencies_np, 95)),
            'p99_latency_ms': float(np.percentile(latencies_np, 99))
        }

    @staticmethod
    def calculate_pass_rate(results: List[bool]) -> float:
        """
        Calculate the pass rate for a set of validation tests

        Args:
            results: List of boolean results (True for pass, False for fail)

        Returns:
            Pass rate between 0 and 1
        """
        if not results:
            return 0.0
        return sum(results) / len(results)

    @staticmethod
    def measure_function_latency(func, *args, **kwargs) -> tuple:
        """
        Measure the execution time of a function

        Args:
            func: The function to measure
            *args: Arguments to pass to the function
            **kwargs: Keyword arguments to pass to the function

        Returns:
            Tuple of (result, latency_in_ms)
        """
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        latency_ms = (end_time - start_time) * 1000  # Convert to milliseconds
        return result, latency_ms

    @staticmethod
    def validate_threshold(value: float, threshold: float, operator: str = 'gte') -> bool:
        """
        Validate if a value meets a threshold requirement

        Args:
            value: The value to check
            threshold: The threshold to compare against
            operator: The comparison operator ('gte', 'gt', 'lte', 'lt', 'eq', 'ne')

        Returns:
            True if the value meets the threshold, False otherwise
        """
        if operator == 'gte':
            return value >= threshold
        elif operator == 'gt':
            return value > threshold
        elif operator == 'lte':
            return value <= threshold
        elif operator == 'lt':
            return value < threshold
        elif operator == 'eq':
            return value == threshold
        elif operator == 'ne':
            return value != threshold
        else:
            raise ValueError(f"Unknown operator: {operator}")

    @staticmethod
    def calculate_metadata_integrity_score(results: List[Dict[str, bool]]) -> float:
        """
        Calculate metadata integrity score based on validation results

        Args:
            results: List of metadata validation results for each chunk

        Returns:
            Integrity score between 0 and 1
        """
        if not results:
            return 1.0

        total_checks = 0
        passed_checks = 0

        for result in results:
            for field, is_valid in result.items():
                total_checks += 1
                if is_valid:
                    passed_checks += 1

        return passed_checks / total_checks if total_checks > 0 else 1.0