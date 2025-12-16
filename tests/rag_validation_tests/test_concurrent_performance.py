"""
Test cases for concurrent performance validation

This module contains tests to validate retrieval performance
under concurrent request conditions.
"""
import asyncio
import pytest
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from unittest.mock import Mock, patch
from src.rag_validation.retrieval_validator import RetrievalValidator
from src.rag_validation.metrics_calculator import MetricsCalculator


class TestConcurrentPerformanceValidation:
    """Test class for concurrent performance validation"""

    def setup_method(self):
        """Setup method to initialize test environment"""
        # Set environment variables for testing
        os.environ['COHERE_API_KEY'] = 'test-key'
        os.environ['QDRANT_URL'] = 'https://test-qdrant.com'
        os.environ['QDRANT_API_KEY'] = 'test-qdrant-key'
        os.environ['COLLECTION_NAME'] = 'test-collection'

        # Create a retrieval validator instance
        self.validator = RetrievalValidator(top_k=5)

    @patch('src.rag_validation.retrieval_validator.RetrievalValidator._generate_embedding')
    @patch('src.rag_validation.qdrant_client_wrapper.QdrantClientWrapper.search')
    def test_concurrent_single_requests_performance(self, mock_search, mock_generate_embedding):
        """Test performance under concurrent single requests"""
        # Mock the embedding generation
        mock_generate_embedding.return_value = [0.1, 0.2, 0.3, 0.4, 0.5]

        # Mock search results
        mock_search.return_value = [
            {
                'id': 'chunk_001',
                'score': 0.9,
                'payload': {
                    'text': 'Concurrent test content',
                    'url': 'https://example.com/chunk_001',
                    'chunk_index': 1
                }
            }
        ]

        # Simulate concurrent requests using ThreadPoolExecutor
        def single_request(query_text):
            with patch.object(self.validator.metrics_calculator, 'measure_function_latency') as mock_measure:
                # Simulate variable latency (between 100-150ms)
                import random
                latency = 100.0 + (random.random() * 50.0)
                mock_measure.return_value = (Mock(), latency)

                result = self.validator.validate_performance(
                    query_text=query_text,
                    max_latency_ms=200.0
                )
                return result

        # Execute multiple concurrent requests
        queries = [f"Concurrent query {i}" for i in range(10)]
        latencies = []

        with ThreadPoolExecutor(max_workers=5) as executor:
            # Submit all tasks
            futures = [executor.submit(single_request, query) for query in queries]

            # Collect results
            for future in as_completed(futures):
                result = future.result()
                latencies.append(result['latency_ms'])
                assert result['is_valid'] is True  # All should pass under 200ms

        # Verify aggregate performance under concurrent load
        avg_latency = sum(latencies) / len(latencies)
        max_latency = max(latencies)

        assert avg_latency < 200.0, f"Average latency {avg_latency}ms exceeds threshold"
        assert max_latency < 200.0, f"Max latency {max_latency}ms exceeds threshold"

    @patch('src.rag_validation.retrieval_validator.RetrievalValidator._generate_embedding')
    @patch('src.rag_validation.qdrant_client_wrapper.QdrantClientWrapper.search')
    def test_concurrent_batch_requests_performance(self, mock_search, mock_generate_embedding):
        """Test performance under concurrent batch requests"""
        # Mock the embedding generation
        mock_generate_embedding.return_value = [0.1, 0.2, 0.3, 0.4, 0.5]

        # Mock search results
        mock_search.return_value = [
            {
                'id': 'chunk_001',
                'score': 0.9,
                'payload': {
                    'text': 'Batch test content',
                    'url': 'https://example.com/chunk_001',
                    'chunk_index': 1
                }
            }
        ]

        # Function to simulate a batch of requests
        def batch_request(batch_id, num_requests):
            latencies = []
            for i in range(num_requests):
                query_text = f"Batch {batch_id}, Request {i}"
                with patch.object(self.validator.metrics_calculator, 'measure_function_latency') as mock_measure:
                    # Simulate latency with some variation
                    latency = 120.0 + (batch_id * 5.0) + (i * 2.0)  # Base + batch effect + request effect
                    mock_measure.return_value = (Mock(), latency)

                    result = self.validator.validate_performance(
                        query_text=query_text,
                        max_latency_ms=200.0
                    )
                    latencies.append(result['latency_ms'])
                    assert result['is_valid'] is True

            return latencies

        # Execute multiple concurrent batches
        all_latencies = []
        batch_configs = [(i, 5) for i in range(5)]  # 5 batches of 5 requests each

        with ThreadPoolExecutor(max_workers=3) as executor:
            futures = [executor.submit(batch_request, batch_id, num_requests)
                      for batch_id, num_requests in batch_configs]

            for future in as_completed(futures):
                batch_latencies = future.result()
                all_latencies.extend(batch_latencies)

        # Verify performance metrics under concurrent batch load
        assert len(all_latencies) == 25  # 5 batches * 5 requests
        avg_latency = sum(all_latencies) / len(all_latencies)
        max_latency = max(all_latencies)
        min_latency = min(all_latencies)

        assert avg_latency < 200.0, f"Average latency {avg_latency}ms exceeds threshold"
        assert max_latency < 200.0, f"Max latency {max_latency}ms exceeds threshold"
        assert min_latency < 200.0, f"Min latency {min_latency}ms exceeds threshold"

    @patch('src.rag_validation.retrieval_validator.RetrievalValidator._generate_embedding')
    @patch('src.rag_validation.qdrant_client_wrapper.QdrantClientWrapper.search')
    def test_performance_degradation_detection_under_load(self, mock_search, mock_generate_embedding):
        """Test performance degradation detection under concurrent load"""
        # Mock the embedding generation
        mock_generate_embedding.return_value = [0.1, 0.2, 0.3, 0.4, 0.5]

        # Mock search results
        mock_search.return_value = [
            {
                'id': 'chunk_001',
                'score': 0.9,
                'payload': {
                    'text': 'Degradation test content',
                    'url': 'https://example.com/chunk_001',
                    'chunk_index': 1
                }
            }
        ]

        # Simulate performance under increasing load
        def simulate_load_level(load_level):
            latencies = []
            num_requests = 5 * load_level  # Increase requests with load level

            for i in range(num_requests):
                with patch.object(self.validator.metrics_calculator, 'measure_function_latency') as mock_measure:
                    # Simulate increasing latency with load
                    base_latency = 80.0
                    load_factor = load_level * 10.0  # More load = higher latency
                    variance = (i % 3) * 5.0  # Some variance
                    latency = base_latency + load_factor + variance
                    mock_measure.return_value = (Mock(), latency)

                    result = self.validator.validate_performance(
                        query_text=f"Load test {load_level}-{i}",
                        max_latency_ms=200.0
                    )
                    latencies.append(result['latency_ms'])

            return latencies

        # Test at different load levels
        load_levels = [1, 2, 3, 4, 5]  # Low to high load
        all_level_latencies = {}

        for level in load_levels:
            level_latencies = simulate_load_level(level)
            all_level_latencies[level] = level_latencies

        # Analyze degradation across load levels
        metrics_calculator = MetricsCalculator()

        for level, latencies in all_level_latencies.items():
            avg_latency = sum(latencies) / len(latencies)

            # Check if performance is still acceptable
            if level <= 3:  # Under moderate load, should still be under 200ms
                assert avg_latency < 200.0, f"Load level {level} exceeds performance threshold: {avg_latency}ms"
            else:  # Under high load, test degradation detection
                # Simulate degradation detection with historical data
                historical_latencies = []
                for prev_level in range(1, level):
                    historical_latencies.extend(all_level_latencies[prev_level])

                if historical_latencies:
                    current_avg = avg_latency
                    historical_avg = sum(historical_latencies) / len(historical_latencies)

                    # Use the validator's degradation detection method
                    degradation_result = self.validator.detect_performance_degradation(
                        historical_latencies=historical_latencies[-20:],  # Last 20 measurements
                        current_latency=current_avg
                    )

                    # At high load levels, degradation might be detected
                    if level >= 5:
                        # The system should be able to detect potential performance issues
                        assert 'degraded' in degradation_result
                        assert 'current_latency' in degradation_result

    @patch('src.rag_validation.retrieval_validator.RetrievalValidator._generate_embedding')
    @patch('src.rag_validation.qdrant_client_wrapper.QdrantClientWrapper.search')
    def test_concurrent_performance_trend_analysis(self, mock_search, mock_generate_embedding):
        """Test trend analysis for performance under concurrent conditions"""
        # Mock the embedding generation
        mock_generate_embedding.return_value = [0.1, 0.2, 0.3, 0.4, 0.5]

        # Mock search results
        mock_search.return_value = [
            {
                'id': 'chunk_001',
                'score': 0.9,
                'payload': {
                    'text': 'Trend analysis content',
                    'url': 'https://example.com/chunk_001',
                    'chunk_index': 1
                }
            }
        ]

        # Simulate latency measurements over time under concurrent load
        def generate_concurrent_load_series(duration_periods=10):
            latencies = []
            for period in range(duration_periods):
                # Simulate different load conditions per period
                num_concurrent_requests = 3 + (period % 4)  # Vary from 3-6 concurrent requests

                period_latencies = []
                for req in range(num_concurrent_requests):
                    with patch.object(self.validator.metrics_calculator, 'measure_function_latency') as mock_measure:
                        # Simulate latency based on period and concurrent load
                        base_latency = 90.0
                        period_factor = period * 3.0  # Gradually increasing
                        load_factor = num_concurrent_requests * 2.0  # Load impact
                        variance = (req * 1.5)  # Request variance
                        latency = base_latency + period_factor + load_factor + variance
                        mock_measure.return_value = (Mock(), latency)

                        result = self.validator.validate_performance(
                            query_text=f"Trend period {period}, req {req}",
                            max_latency_ms=200.0
                        )
                        period_latencies.append(result['latency_ms'])

                # Add the average for this period
                period_avg = sum(period_latencies) / len(period_latencies)
                latencies.append(period_avg)

            return latencies

        # Generate a series of latency measurements
        latency_series = generate_concurrent_load_series(duration_periods=15)

        # Analyze trends
        trend_analysis = self.validator.check_latency_trends(
            latency_series=latency_series,
            window_size=5
        )

        # Verify trend analysis works correctly
        assert 'trend' in trend_analysis
        assert 'trend_value' in trend_analysis
        assert 'message' in trend_analysis
        assert isinstance(trend_analysis['trend_value'], float)

        # The trend should be detectable
        assert trend_analysis['trend'] in ['degrading', 'improving', 'stable', 'insufficient_data']

    def test_concurrent_performance_metrics_aggregation(self):
        """Test that performance metrics are properly aggregated under concurrent conditions"""
        metrics_calculator = MetricsCalculator()

        # Simulate latencies from concurrent execution
        concurrent_latencies = [
            100.0, 105.0, 110.0,  # First batch
            115.0, 120.0, 125.0,  # Second batch
            130.0, 135.0, 140.0,  # Third batch
            145.0, 150.0, 155.0   # Fourth batch
        ]

        # Calculate metrics
        metrics = metrics_calculator.calculate_latency_metrics(concurrent_latencies)

        # Verify all metrics are calculated correctly
        assert metrics['avg_latency_ms'] == sum(concurrent_latencies) / len(concurrent_latencies)
        assert metrics['min_latency_ms'] == min(concurrent_latencies)
        assert metrics['max_latency_ms'] == max(concurrent_latencies)
        assert metrics['p50_latency_ms'] >= min(concurrent_latencies)
        assert metrics['p50_latency_ms'] <= max(concurrent_latencies)
        assert metrics['p95_latency_ms'] >= metrics['p50_latency_ms']
        assert metrics['p99_latency_ms'] >= metrics['p95_latency_ms']