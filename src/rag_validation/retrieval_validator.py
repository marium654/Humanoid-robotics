"""
Retrieval Validator for RAG Pipeline Validation

This module provides the core validation logic for the RAG pipeline,
including retrieval accuracy, performance measurement, and metadata validation.
"""
import os
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from .qdrant_client_wrapper import QdrantClientWrapper
from .metrics_calculator import MetricsCalculator
from .models import RetrievalResult, Query, DocumentChunk
from .error_logger import error_logger, ErrorType


class RetrievalValidator:
    """
    A class to validate retrieval operations in the RAG pipeline
    """
    def __init__(self, top_k: int = 5):
        self.top_k = top_k
        self.qdrant_wrapper = QdrantClientWrapper()
        self.metrics_calculator = MetricsCalculator()
        self.logger = logging.getLogger(__name__)

        # Validate connection to Qdrant
        if not self.qdrant_wrapper.validate_connection():
            raise ConnectionError("Failed to connect to Qdrant. Please check your configuration.")

    def validate_retrieval(self, query_text: str, expected_chunks: Optional[List[str]] = None) -> RetrievalResult:
        """
        Validate retrieval for a given query

        Args:
            query_text: The text query to validate
            expected_chunks: List of expected chunk IDs for accuracy validation (optional)

        Returns:
            RetrievalResult object with validation results
        """
        if not query_text.strip():
            raise ValueError("Query text cannot be empty")

        try:
            # Generate embedding for the query using Cohere
            query_embedding = self._generate_embedding(query_text)

            # Perform similarity search in Qdrant
            results, retrieval_time_ms = self.metrics_calculator.measure_function_latency(
                self.qdrant_wrapper.search,
                query_vector=query_embedding,
                top_k=self.top_k
            )

            # Format retrieved chunks
            retrieved_chunks = []
            scores = []
            for result in results:
                payload = result.get('payload', {})
                chunk_info = {
                    'chunk_id': result['id'],
                    'text': payload.get('text', ''),
                    'url': payload.get('url', ''),
                    'chunk_index': payload.get('chunk_index', -1),
                    'similarity_score': result['score']
                }
                retrieved_chunks.append(chunk_info)
                scores.append(result['score'])

            # Create retrieval result object
            retrieval_result = RetrievalResult(
                query_id=f"query_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}",
                retrieved_chunks=retrieved_chunks,
                scores=scores,
                retrieval_time_ms=retrieval_time_ms
            )

            # Calculate accuracy metrics if expected chunks are provided
            if expected_chunks:
                expected_chunk_ids = [chunk['chunk_id'] for chunk in retrieved_chunks]
                accuracy = self.metrics_calculator.calculate_accuracy_at_k(
                    retrieved_chunks=expected_chunk_ids,
                    expected_chunks=expected_chunks,
                    k=self.top_k
                )
                precision = self.metrics_calculator.calculate_precision_at_k(
                    retrieved_chunks=expected_chunk_ids,
                    expected_chunks=expected_chunks,
                    k=self.top_k
                )
                recall = self.metrics_calculator.calculate_recall_at_k(
                    retrieved_chunks=expected_chunk_ids,
                    expected_chunks=expected_chunks,
                    k=self.top_k
                )

                retrieval_result.accuracy_metrics = {
                    'accuracy_at_k': accuracy,
                    'precision_at_k': precision,
                    'recall_at_k': recall,
                    'f1_score': self.metrics_calculator.calculate_f1_score(precision, recall)
                }

            return retrieval_result

        except Exception as e:
            self.logger.error(f"Error validating retrieval for query '{query_text[:50]}...': {str(e)}")
            # Log error using the error logger
            query_id = f"query_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            error_logger.log_retrieval_error(query_id, str(e))
            raise

    def detect_performance_degradation(self, historical_latencies: List[float], current_latency: float,
                                     threshold_multiplier: float = 2.0) -> Dict[str, Any]:
        """
        Detect performance degradation by comparing current latency to historical performance

        Args:
            historical_latencies: List of historical latency measurements
            current_latency: Current latency measurement
            threshold_multiplier: Multiplier for threshold (default: 2.0x the historical average)

        Returns:
            Dictionary with degradation detection results
        """
        if not historical_latencies:
            return {
                'degraded': False,
                'message': 'No historical data for comparison',
                'current_latency': current_latency,
                'historical_avg': 0.0,
                'threshold': 0.0
            }

        # Calculate historical average and set threshold
        historical_avg = sum(historical_latencies) / len(historical_latencies)
        threshold = historical_avg * threshold_multiplier

        # Check if current latency exceeds threshold
        is_degraded = current_latency > threshold

        return {
            'degraded': is_degraded,
            'message': f"Performance {'degraded' if is_degraded else 'normal'}: current {current_latency:.2f}ms vs threshold {threshold:.2f}ms",
            'current_latency': current_latency,
            'historical_avg': historical_avg,
            'threshold': threshold,
            'alert_required': is_degraded
        }

    def check_latency_trends(self, latency_series: List[float], window_size: int = 5) -> Dict[str, Any]:
        """
        Check for latency trends that might indicate performance degradation

        Args:
            latency_series: Series of latency measurements over time
            window_size: Size of sliding window for trend analysis

        Returns:
            Dictionary with trend analysis results
        """
        if len(latency_series) < window_size:
            return {
                'trend': 'insufficient_data',
                'message': f'Need at least {window_size} data points for trend analysis',
                'trend_value': 0.0
            }

        # Get the most recent window
        recent_window = latency_series[-window_size:]
        earlier_window = latency_series[-window_size*2:-window_size]

        # Calculate averages
        recent_avg = sum(recent_window) / len(recent_window)
        if earlier_window:
            earlier_avg = sum(earlier_window) / len(earlier_window)
            trend = (recent_avg - earlier_avg) / earlier_avg if earlier_avg > 0 else 0.0
        else:
            # If no earlier data, compare to overall average
            overall_avg = sum(latency_series[:-window_size]) / len(latency_series[:-window_size]) if len(latency_series) > window_size else recent_avg
            trend = (recent_avg - overall_avg) / overall_avg if overall_avg > 0 else 0.0

        # Determine trend direction
        if trend > 0.1:  # 10% increase
            trend_direction = 'degrading'
        elif trend < -0.1:  # 10% decrease
            trend_direction = 'improving'
        else:
            trend_direction = 'stable'

        return {
            'trend': trend_direction,
            'trend_value': trend,
            'message': f'Latency trend: {trend_direction} ({trend*100:+.2f}%)',
            'recent_avg': recent_avg,
            'is_concerning': trend_direction == 'degrading' and trend > 0.1
        }

    def _generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for the given text using Cohere API

        Args:
            text: The text to generate embedding for

        Returns:
            List of float representing the embedding vector
        """
        # Import here to avoid dependency issues if cohere is not available
        try:
            import cohere
        except ImportError:
            raise ImportError("Cohere library is required for embedding generation. Install with 'pip install cohere'")

        # Get API key from environment
        api_key = os.getenv("COHERE_API_KEY")
        if not api_key:
            raise ValueError("COHERE_API_KEY environment variable is required for embedding generation")

        # Initialize Cohere client
        co = cohere.Client(api_key)

        try:
            # Generate embedding
            response = co.embed(
                texts=[text],
                model="embed-english-v3.0",  # Using a common Cohere embedding model
                input_type="search_query"  # Specify the input type for better embeddings
            )

            # Extract embedding from response
            embedding = response.embeddings[0]  # Get the first (and only) embedding
            return embedding

        except Exception as e:
            self.logger.error(f"Error generating embedding for text '{text[:50]}...': {str(e)}")
            error_logger.log_connection_error("Cohere API", str(e))
            raise

    def validate_accuracy(self, query_text: str, expected_chunks: List[str], threshold: float = 0.95) -> Dict[str, Any]:
        """
        Validate retrieval accuracy against expected results

        Args:
            query_text: The query text to test
            expected_chunks: List of expected chunk IDs
            threshold: Minimum accuracy threshold (default: 0.95 for 95%)

        Returns:
            Dictionary with validation results
        """
        retrieval_result = self.validate_retrieval(query_text, expected_chunks)

        # Calculate accuracy metrics
        retrieved_chunk_ids = [chunk['chunk_id'] for chunk in retrieval_result.retrieved_chunks]
        accuracy = self.metrics_calculator.calculate_accuracy_at_k(
            retrieved_chunks=retrieved_chunk_ids,
            expected_chunks=expected_chunks,
            k=self.top_k
        )

        # Check if accuracy meets threshold
        is_valid = accuracy >= threshold

        return {
            'query_text': query_text,
            'retrieval_result': retrieval_result,
            'accuracy': accuracy,
            'threshold': threshold,
            'is_valid': is_valid,
            'accuracy_metrics': retrieval_result.accuracy_metrics
        }

    def validate_performance(self, query_text: str, max_latency_ms: float = 200.0) -> Dict[str, Any]:
        """
        Validate retrieval performance against latency requirements

        Args:
            query_text: The query text to test
            max_latency_ms: Maximum allowed latency in milliseconds (default: 200ms)

        Returns:
            Dictionary with validation results
        """
        retrieval_result = self.validate_retrieval(query_text)

        # Check if latency meets requirement
        is_valid = retrieval_result.retrieval_time_ms < max_latency_ms

        return {
            'query_text': query_text,
            'retrieval_result': retrieval_result,
            'latency_ms': retrieval_result.retrieval_time_ms,
            'max_latency_ms': max_latency_ms,
            'is_valid': is_valid
        }

    def validate_metadata_integrity(self, query_text: str) -> Dict[str, Any]:
        """
        Validate metadata integrity of retrieved chunks

        Args:
            query_text: The query text to test

        Returns:
            Dictionary with validation results
        """
        retrieval_result = self.validate_retrieval(query_text)

        # Validate metadata for each retrieved chunk
        metadata_validations = []
        invalid_chunks = []  # Track chunks with metadata issues

        for chunk in retrieval_result.retrieved_chunks:
            chunk_validation = {
                'chunk_id': chunk['chunk_id'],
                'url_valid': bool(chunk['url']),
                'chunk_index_valid': isinstance(chunk['chunk_index'], int) and chunk['chunk_index'] >= 0,
                'text_content_valid': bool(chunk['text'].strip())
            }
            metadata_validations.append(chunk_validation)

            # Track invalid chunks for error logging
            if not (chunk_validation['url_valid'] and
                    chunk_validation['chunk_index_valid'] and
                    chunk_validation['text_content_valid']):
                invalid_chunks.append({
                    'chunk_id': chunk['chunk_id'],
                    'url': chunk['url'],
                    'chunk_index': chunk['chunk_index'],
                    'text_length': len(chunk['text']),
                    'issues': [
                        'invalid_url' if not chunk_validation['url_valid'] else None,
                        'invalid_chunk_index' if not chunk_validation['chunk_index_valid'] else None,
                        'invalid_text_content' if not chunk_validation['text_content_valid'] else None
                    ]
                })

        # Calculate overall metadata integrity score
        integrity_score = self.metrics_calculator.calculate_metadata_integrity_score([{
            'url_valid': v['url_valid'],
            'chunk_index_valid': v['chunk_index_valid'],
            'text_content_valid': v['text_content_valid']
        } for v in metadata_validations])

        # Check if integrity meets threshold (100% for metadata)
        is_valid = integrity_score >= 1.0

        # Log metadata validation errors if any invalid chunks exist
        if invalid_chunks:
            self.logger.warning(
                f"Metadata validation failed for {len(invalid_chunks)} out of {len(retrieval_result.retrieved_chunks)} chunks. "
                f"Query: '{query_text[:50]}...', Invalid chunks: {[c['chunk_id'] for c in invalid_chunks]}"
            )

            # Log details for each invalid chunk using error logger
            for invalid_chunk in invalid_chunks:
                issues = [issue for issue in invalid_chunk['issues'] if issue]
                error_logger.log_malformed_metadata_error(
                    chunk_id=invalid_chunk['chunk_id'],
                    metadata={
                        'url': invalid_chunk['url'],
                        'chunk_index': invalid_chunk['chunk_index'],
                        'text_length': invalid_chunk['text_length'],
                        'issues': issues
                    },
                    description=f"Metadata validation failed: {', '.join(issues)}"
                )

        return {
            'query_text': query_text,
            'retrieval_result': retrieval_result,
            'metadata_validations': metadata_validations,
            'integrity_score': integrity_score,
            'is_valid': is_valid,
            'invalid_chunks_count': len(invalid_chunks),
            'total_chunks_count': len(retrieval_result.retrieved_chunks)
        }

    def batch_validate(self, test_cases: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Perform batch validation for multiple test cases

        Args:
            test_cases: List of test case dictionaries with query_text and expected_chunks

        Returns:
            List of validation results for each test case
        """
        results = []
        for test_case in test_cases:
            query_text = test_case.get('query_text', '')
            expected_chunks = test_case.get('expected_chunks', [])

            try:
                validation_result = self.validate_accuracy(query_text, expected_chunks)
                results.append({
                    'test_case': test_case,
                    'validation_result': validation_result,
                    'status': 'success'
                })
            except Exception as e:
                results.append({
                    'test_case': test_case,
                    'error': str(e),
                    'status': 'error'
                })

        return results