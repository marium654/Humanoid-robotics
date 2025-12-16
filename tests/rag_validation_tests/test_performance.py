"""
Test cases for retrieval performance validation

This module contains tests to validate that the retrieval system
performs efficiently with latency under 200ms as required.
"""
import pytest
import os
import time
from unittest.mock import Mock, patch
from src.rag_validation.retrieval_validator import RetrievalValidator
from src.rag_validation.metrics_calculator import MetricsCalculator


class TestPerformanceValidation:
    """Test class for performance validation"""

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
    def test_performance_under_threshold(self, mock_search, mock_generate_embedding):
        """Test that retrieval performance meets the 200ms threshold"""
        # Mock the embedding generation
        mock_generate_embedding.return_value = [0.1, 0.2, 0.3, 0.4, 0.5]

        # Mock the search results
        mock_search.return_value = [
            {
                'id': 'chunk_001',
                'score': 0.9,
                'payload': {
                    'text': 'Relevant content',
                    'url': 'https://example.com/chunk_001',
                    'chunk_index': 1
                }
            }
        ]

        # Perform performance validation
        result = self.validator.validate_performance(
            query_text="Test performance query",
            max_latency_ms=200.0
        )

        # Assertions
        assert result['is_valid'] is True
        assert result['latency_ms'] < 200.0
        assert result['max_latency_ms'] == 200.0

    @patch('src.rag_validation.retrieval_validator.RetrievalValidator._generate_embedding')
    @patch('src.rag_validation.qdrant_client_wrapper.QdrantClientWrapper.search')
    def test_performance_over_threshold(self, mock_search, mock_generate_embedding):
        """Test that retrieval performance fails when over the threshold"""
        # Mock the embedding generation
        mock_generate_embedding.return_value = [0.1, 0.2, 0.3, 0.4, 0.5]

        # Mock the search results
        mock_search.return_value = [
            {
                'id': 'chunk_001',
                'score': 0.9,
                'payload': {
                    'text': 'Relevant content',
                    'url': 'https://example.com/chunk_001',
                    'chunk_index': 1
                }
            }
        ]

        # Mock the retrieval to take longer than 200ms by patching measure_function_latency
        with patch.object(self.validator.metrics_calculator, 'measure_function_latency') as mock_measure:
            mock_measure.return_value = (Mock(), 250.0)  # Return result and 250ms latency

            # Perform performance validation
            result = self.validator.validate_performance(
                query_text="Test slow query",
                max_latency_ms=200.0
            )

            # Assertions
            assert result['is_valid'] is False
            assert result['latency_ms'] == 250.0
            assert result['max_latency_ms'] == 200.0

    def test_latency_metrics_calculation(self):
        """Test the calculation of various latency metrics"""
        metrics = MetricsCalculator()

        # Test with various latency values
        latencies = [100.0, 150.0, 200.0, 250.0, 300.0]
        latency_metrics = metrics.calculate_latency_metrics(latencies)

        # Assertions
        assert latency_metrics['avg_latency_ms'] == 200.0  # (100+150+200+250+300)/5
        assert latency_metrics['min_latency_ms'] == 100.0
        assert latency_metrics['max_latency_ms'] == 300.0
        # For 5 values, p50 (median) should be 200.0
        assert latency_metrics['p50_latency_ms'] == 200.0
        # For 5 values, p95 would be the 4th value (250.0) using linear interpolation
        assert latency_metrics['p95_latency_ms'] >= 250.0

    def test_empty_latency_metrics(self):
        """Test latency metrics with empty list"""
        metrics = MetricsCalculator()

        latency_metrics = metrics.calculate_latency_metrics([])
        assert latency_metrics['avg_latency_ms'] == 0.0
        assert latency_metrics['min_latency_ms'] == 0.0
        assert latency_metrics['max_latency_ms'] == 0.0
        assert latency_metrics['p50_latency_ms'] == 0.0
        assert latency_metrics['p95_latency_ms'] == 0.0
        assert latency_metrics['p99_latency_ms'] == 0.0

    @patch('src.rag_validation.retrieval_validator.RetrievalValidator._generate_embedding')
    @patch('src.rag_validation.qdrant_client_wrapper.QdrantClientWrapper.search')
    def test_multiple_performance_scenarios(self, mock_search, mock_generate_embedding):
        """Test performance validation across multiple scenarios"""
        # Mock the embedding generation
        mock_generate_embedding.return_value = [0.1, 0.2, 0.3, 0.4, 0.5]

        # Scenario 1: Fast query
        mock_search.return_value = [
            {
                'id': 'chunk_001',
                'score': 0.9,
                'payload': {
                    'text': 'Fast result',
                    'url': 'https://example.com/chunk_001',
                    'chunk_index': 1
                }
            }
        ]

        with patch.object(self.validator.metrics_calculator, 'measure_function_latency') as mock_measure:
            mock_measure.return_value = (Mock(), 150.0)  # 150ms

            result1 = self.validator.validate_performance(
                query_text="Fast query",
                max_latency_ms=200.0
            )
            assert result1['is_valid'] is True

        # Scenario 2: Slow query
        with patch.object(self.validator.metrics_calculator, 'measure_function_latency') as mock_measure:
            mock_measure.return_value = (Mock(), 250.0)  # 250ms

            result2 = self.validator.validate_performance(
                query_text="Slow query",
                max_latency_ms=200.0
            )
            assert result2['is_valid'] is False

    @patch('src.rag_validation.retrieval_validator.RetrievalValidator._generate_embedding')
    @patch('src.rag_validation.qdrant_client_wrapper.QdrantClientWrapper.search')
    def test_latency_measurement_accuracy(self, mock_search, mock_generate_embedding):
        """Test the accuracy of latency measurement"""
        # Mock the embedding generation
        mock_generate_embedding.return_value = [0.1, 0.2, 0.3, 0.4, 0.5]

        # Mock search results
        mock_search.return_value = [
            {
                'id': 'chunk_001',
                'score': 0.9,
                'payload': {
                    'text': 'Test content',
                    'url': 'https://example.com/chunk_001',
                    'chunk_index': 1
                }
            }
        ]

        # Test the measure_function_latency method directly
        test_func = lambda: time.sleep(0.01)  # Sleep for 10ms
        _, measured_latency = self.validator.metrics_calculator.measure_function_latency(test_func)

        # The measured latency should be at least 10ms (and realistically not much more with small overhead)
        assert measured_latency >= 10.0  # At least 10ms
        assert measured_latency < 50.0  # Less than 50ms (including overhead)

    @pytest.mark.parametrize("latency,expected_valid", [
        (100.0, True),   # Well under threshold
        (199.9, True),   # Just under threshold
        (200.0, False),  # At threshold (should fail as < 200ms required)
        (250.0, False),  # Over threshold
    ])
    @patch('src.rag_validation.retrieval_validator.RetrievalValidator._generate_embedding')
    @patch('src.rag_validation.qdrant_client_wrapper.QdrantClientWrapper.search')
    def test_parametrized_performance_thresholds(self, mock_search, mock_generate_embedding, latency, expected_valid):
        """Parametrized test for different latency values against threshold"""
        # Mock the embedding generation
        mock_generate_embedding.return_value = [0.1, 0.2, 0.3, 0.4, 0.5]

        # Mock search results
        mock_search.return_value = [
            {
                'id': 'chunk_001',
                'score': 0.9,
                'payload': {
                    'text': 'Test content',
                    'url': 'https://example.com/chunk_001',
                    'chunk_index': 1
                }
            }
        ]

        with patch.object(self.validator.metrics_calculator, 'measure_function_latency') as mock_measure:
            mock_measure.return_value = (Mock(), latency)

            result = self.validator.validate_performance(
                query_text="Parametrized test query",
                max_latency_ms=200.0
            )

            assert result['is_valid'] == expected_valid

    @patch('src.rag_validation.retrieval_validator.RetrievalValidator._generate_embedding')
    @patch('src.rag_validation.qdrant_client_wrapper.QdrantClientWrapper.search')
    def test_performance_validation_integration(self, mock_search, mock_generate_embedding):
        """Test performance validation as part of overall validation process"""
        # Mock the embedding generation
        mock_generate_embedding.return_value = [0.1, 0.2, 0.3, 0.4, 0.5]

        # Mock search results
        mock_search.return_value = [
            {
                'id': 'chunk_001',
                'score': 0.9,
                'payload': {
                    'text': 'Integration test content',
                    'url': 'https://example.com/chunk_001',
                    'chunk_index': 1
                }
            }
        ]

        with patch.object(self.validator.metrics_calculator, 'measure_function_latency') as mock_measure:
            mock_measure.return_value = (Mock(), 180.0)  # Under threshold

            # Test that performance validation works in integration
            performance_result = self.validator.validate_performance(
                query_text="Integration test query",
                max_latency_ms=200.0
            )

            assert performance_result['is_valid'] is True
            assert performance_result['latency_ms'] == 180.0
            assert performance_result['max_latency_ms'] == 200.0

    @patch('src.rag_validation.retrieval_validator.RetrievalValidator._generate_embedding')
    @patch('src.rag_validation.qdrant_client_wrapper.QdrantClientWrapper.search')
    def test_performance_benchmark_tests(self, mock_search, mock_generate_embedding):
        """Create performance benchmark tests with timing assertions"""
        # Mock the embedding generation
        mock_generate_embedding.return_value = [0.1, 0.2, 0.3, 0.4, 0.5]

        # Mock search results
        mock_search.return_value = [
            {
                'id': 'chunk_001',
                'score': 0.9,
                'payload': {
                    'text': 'Benchmark test content',
                    'url': 'https://example.com/chunk_001',
                    'chunk_index': 1
                }
            }
        ]

        # Test 1: Single query performance benchmark
        with patch.object(self.validator.metrics_calculator, 'measure_function_latency') as mock_measure:
            mock_measure.return_value = (Mock(), 120.0)  # 120ms for single query

            result = self.validator.validate_performance(
                query_text="Benchmark single query",
                max_latency_ms=200.0
            )

            assert result['is_valid'] is True
            assert result['latency_ms'] == 120.0
            # Performance should be well within the 200ms requirement
            assert result['latency_ms'] < result['max_latency_ms']

        # Test 2: Multiple queries timing benchmark
        latencies = []
        for i in range(5):
            with patch.object(self.validator.metrics_calculator, 'measure_function_latency') as mock_measure:
                latency = 100.0 + (i * 10.0)  # Increasing latency: 100, 110, 120, 130, 140
                mock_measure.return_value = (Mock(), latency)

                result = self.validator.validate_performance(
                    query_text=f"Benchmark query {i}",
                    max_latency_ms=200.0
                )

                latencies.append(result['latency_ms'])
                assert result['is_valid'] is True  # All should pass under 200ms

        # Calculate and verify aggregate metrics
        avg_latency = sum(latencies) / len(latencies)
        max_latency = max(latencies)

        assert avg_latency < 200.0
        assert max_latency < 200.0

        # Test 3: Benchmark with various query complexities
        complexity_tests = [
            ("short", 80.0),
            ("medium length query for testing", 100.0),
            ("very long query that might take more time to process and validate the performance under different conditions", 150.0)
        ]

        for query_text, expected_latency in complexity_tests:
            with patch.object(self.validator.metrics_calculator, 'measure_function_latency') as mock_measure:
                mock_measure.return_value = (Mock(), expected_latency)

                result = self.validator.validate_performance(
                    query_text=query_text,
                    max_latency_ms=200.0
                )

                assert result['is_valid'] is True
                assert result['latency_ms'] == expected_latency

    @patch('src.rag_validation.retrieval_validator.RetrievalValidator._generate_embedding')
    @patch('src.rag_validation.qdrant_client_wrapper.QdrantClientWrapper.search')
    def test_timing_assertions_for_different_scenarios(self, mock_search, mock_generate_embedding):
        """Test timing assertions for different performance scenarios"""
        # Mock the embedding generation
        mock_generate_embedding.return_value = [0.1, 0.2, 0.3, 0.4, 0.5]

        # Mock search results
        mock_search.return_value = [
            {
                'id': 'chunk_001',
                'score': 0.9,
                'payload': {
                    'text': 'Timing test content',
                    'url': 'https://example.com/chunk_001',
                    'chunk_index': 1
                }
            }
        ]

        # Define performance expectations
        performance_expectations = {
            'fast_queries': {'max_latency': 100.0, 'description': 'Simple queries'},
            'medium_queries': {'max_latency': 150.0, 'description': 'Medium complexity queries'},
            'complex_queries': {'max_latency': 200.0, 'description': 'Complex queries'}
        }

        # Test different query categories
        for category, specs in performance_expectations.items():
            with patch.object(self.validator.metrics_calculator, 'measure_function_latency') as mock_measure:
                # Simulate different latency based on category
                if category == 'fast_queries':
                    latency = 75.0
                elif category == 'medium_queries':
                    latency = 125.0
                else:  # complex_queries
                    latency = 175.0

                mock_measure.return_value = (Mock(), latency)

                result = self.validator.validate_performance(
                    query_text=f"{category} test query",
                    max_latency_ms=specs['max_latency']
                )

                # Each category should meet its specific performance target
                assert result['is_valid'] is True
                assert result['latency_ms'] < specs['max_latency']

                # But all should also meet the general 200ms requirement
                assert result['latency_ms'] < 200.0