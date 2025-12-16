"""
Test cases for retrieval accuracy validation

This module contains tests to validate that the retrieval system
accurately returns relevant document chunks with at least 95% accuracy.
"""
import pytest
import os
from unittest.mock import Mock, patch
from src.rag_validation.retrieval_validator import RetrievalValidator
from src.rag_validation.metrics_calculator import MetricsCalculator


class TestRetrievalAccuracy:
    """Test class for retrieval accuracy validation"""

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
    def test_accuracy_above_threshold(self, mock_search, mock_generate_embedding):
        """Test that retrieval accuracy meets or exceeds 95% threshold"""
        # Mock the embedding generation
        mock_generate_embedding.return_value = [0.1, 0.2, 0.3, 0.4, 0.5]

        # Mock the search results - simulating perfect match
        mock_search.return_value = [
            {
                'id': 'chunk_001',
                'score': 0.95,
                'payload': {
                    'text': 'This is a relevant chunk',
                    'url': 'https://example.com/chunk_001',
                    'chunk_index': 1
                }
            },
            {
                'id': 'chunk_002',
                'score': 0.85,
                'payload': {
                    'text': 'This is another relevant chunk',
                    'url': 'https://example.com/chunk_002',
                    'chunk_index': 2
                }
            }
        ]

        # Define expected chunks for this test
        expected_chunks = ['chunk_001', 'chunk_002']

        # Perform validation
        result = self.validator.validate_accuracy(
            query_text="What are the key principles of humanoid robotics?",
            expected_chunks=expected_chunks,
            threshold=0.95
        )

        # Assertions
        assert result['is_valid'] is True
        assert result['accuracy'] >= 0.95
        assert result['threshold'] == 0.95

    @patch('src.rag_validation.retrieval_validator.RetrievalValidator._generate_embedding')
    @patch('src.rag_validation.qdrant_client_wrapper.QdrantClientWrapper.search')
    def test_accuracy_below_threshold(self, mock_search, mock_generate_embedding):
        """Test that retrieval accuracy fails when below threshold"""
        # Mock the embedding generation
        mock_generate_embedding.return_value = [0.1, 0.2, 0.3, 0.4, 0.5]

        # Mock the search results - simulating poor match
        mock_search.return_value = [
            {
                'id': 'chunk_999',  # Different from expected
                'score': 0.75,
                'payload': {
                    'text': 'This is an irrelevant chunk',
                    'url': 'https://example.com/chunk_999',
                    'chunk_index': 999
                }
            }
        ]

        # Define expected chunks for this test
        expected_chunks = ['chunk_001', 'chunk_002']

        # Perform validation
        result = self.validator.validate_accuracy(
            query_text="What are the key principles of humanoid robotics?",
            expected_chunks=expected_chunks,
            threshold=0.95
        )

        # Assertions
        assert result['is_valid'] is False
        assert result['accuracy'] < 0.95
        assert result['threshold'] == 0.95

    def test_accuracy_calculation_method(self):
        """Test the accuracy calculation method directly"""
        metrics = MetricsCalculator()

        # Test case: 4 out of 5 expected chunks retrieved
        retrieved = ['chunk_1', 'chunk_2', 'chunk_3', 'chunk_4', 'chunk_6']
        expected = ['chunk_1', 'chunk_2', 'chunk_3', 'chunk_4', 'chunk_5']
        accuracy = metrics.calculate_accuracy_at_k(retrieved, expected, k=5)

        # Only 4 out of 5 expected chunks were retrieved, so accuracy should be 0.8
        assert accuracy == 0.8

    def test_accuracy_calculation_with_empty_expected(self):
        """Test accuracy calculation when no expected chunks provided"""
        metrics = MetricsCalculator()

        retrieved = ['chunk_1', 'chunk_2']
        expected = []
        accuracy = metrics.calculate_accuracy_at_k(retrieved, expected, k=5)

        # When no expected chunks, accuracy should be 1.0
        assert accuracy == 1.0

    @patch('src.rag_validation.retrieval_validator.RetrievalValidator._generate_embedding')
    @patch('src.rag_validation.qdrant_client_wrapper.QdrantClientWrapper.search')
    def test_validate_retrieval_method(self, mock_search, mock_generate_embedding):
        """Test the base validate_retrieval method"""
        # Mock the embedding generation
        mock_generate_embedding.return_value = [0.1, 0.2, 0.3, 0.4, 0.5]

        # Mock the search results
        mock_search.return_value = [
            {
                'id': 'chunk_001',
                'score': 0.9,
                'payload': {
                    'text': 'Relevant content here',
                    'url': 'https://example.com/chunk_001',
                    'chunk_index': 1
                }
            }
        ]

        # Perform basic retrieval validation
        result = self.validator.validate_retrieval(
            query_text="Test query",
            expected_chunks=['chunk_001']
        )

        # Assertions
        assert result.query_id is not None
        assert len(result.retrieved_chunks) == 1
        assert result.retrieved_chunks[0]['chunk_id'] == 'chunk_001'
        assert result.retrieval_time_ms >= 0
        assert result.accuracy_metrics is not None

    def test_metrics_calculator_precision_recall(self):
        """Test precision and recall calculations"""
        metrics = MetricsCalculator()

        # Test precision: 3 retrieved, 2 relevant
        retrieved = ['chunk_1', 'chunk_2', 'chunk_3']
        expected = ['chunk_1', 'chunk_2', 'chunk_4']  # chunk_4 not retrieved
        precision = metrics.calculate_precision_at_k(retrieved, expected, k=5)
        recall = metrics.calculate_recall_at_k(retrieved, expected, k=5)

        # Precision = 2/3 (2 relevant out of 3 retrieved)
        # Recall = 2/3 (2 retrieved out of 3 expected)
        assert precision == 2/3
        assert recall == 2/3

    @pytest.mark.parametrize("retrieved,expected,expected_accuracy", [
        (['a', 'b', 'c'], ['a', 'b'], 1.0),  # All expected retrieved
        (['a'], ['a', 'b'], 0.5),  # Half of expected retrieved
        ([], ['a', 'b'], 0.0),  # None retrieved
        (['a', 'b'], [], 1.0),  # No expected chunks
    ])
    def test_accuracy_calculation_parametrized(self, retrieved, expected, expected_accuracy):
        """Parametrized test for various accuracy scenarios"""
        metrics = MetricsCalculator()
        accuracy = metrics.calculate_accuracy_at_k(retrieved, expected, k=5)
        assert accuracy == expected_accuracy

    @patch('src.rag_validation.retrieval_validator.RetrievalValidator._generate_embedding')
    @patch('src.rag_validation.qdrant_client_wrapper.QdrantClientWrapper.search')
    def test_comprehensive_accuracy_validation_multiple_scenarios(self, mock_search, mock_generate_embedding):
        """Test comprehensive accuracy validation across multiple scenarios"""
        # Mock the embedding generation
        mock_generate_embedding.return_value = [0.1, 0.2, 0.3, 0.4, 0.5]

        # Test scenario 1: Introduction chapter query
        mock_search.return_value = [
            {
                'id': 'intro_chunk_001',
                'score': 0.95,
                'payload': {
                    'text': 'Humanoid robotics is a field that combines robotics and artificial intelligence',
                    'url': 'https://book.example.com/chapter1/intro_chunk_001',
                    'chunk_index': 1
                }
            },
            {
                'id': 'intro_chunk_002',
                'score': 0.88,
                'payload': {
                    'text': 'Key principles include mobility, dexterity, and human-like interaction',
                    'url': 'https://book.example.com/chapter1/intro_chunk_002',
                    'chunk_index': 2
                }
            }
        ]

        result1 = self.validator.validate_accuracy(
            query_text="What is humanoid robotics?",
            expected_chunks=['intro_chunk_001', 'intro_chunk_002'],
            threshold=0.95
        )
        assert result1['is_valid'] is True

        # Test scenario 2: Control systems chapter query
        mock_search.return_value = [
            {
                'id': 'control_chunk_001',
                'score': 0.92,
                'payload': {
                    'text': 'Control systems in humanoid robots use feedback loops',
                    'url': 'https://book.example.com/chapter3/control_chunk_001',
                    'chunk_index': 1
                }
            },
            {
                'id': 'control_chunk_002',
                'score': 0.85,
                'payload': {
                    'text': 'PID controllers are commonly used for motor control',
                    'url': 'https://book.example.com/chapter3/control_chunk_002',
                    'chunk_index': 2
                }
            },
            {
                'id': 'control_chunk_003',
                'score': 0.78,
                'payload': {
                    'text': 'Balance control requires real-time adjustments',
                    'url': 'https://book.example.com/chapter3/control_chunk_003',
                    'chunk_index': 3
                }
            }
        ]

        result2 = self.validator.validate_accuracy(
            query_text="How do humanoid robots control their movements?",
            expected_chunks=['control_chunk_001', 'control_chunk_002'],
            threshold=0.95
        )
        assert result2['is_valid'] is True  # Should pass as 2/2 expected chunks retrieved

        # Test scenario 3: Balance chapter query
        mock_search.return_value = [
            {
                'id': 'balance_chunk_001',
                'score': 0.90,
                'payload': {
                    'text': 'Zero Moment Point (ZMP) is a key concept in balance control',
                    'url': 'https://book.example.com/chapter5/balance_chunk_001',
                    'chunk_index': 1
                }
            }
        ]

        result3 = self.validator.validate_accuracy(
            query_text="How do humanoid robots maintain balance?",
            expected_chunks=['balance_chunk_001', 'balance_chunk_002'],  # balance_chunk_002 not retrieved
            threshold=0.95
        )
        assert result3['is_valid'] is False  # Should fail as only 1/2 expected chunks retrieved

    @patch('src.rag_validation.retrieval_validator.RetrievalValidator._generate_embedding')
    @patch('src.rag_validation.qdrant_client_wrapper.QdrantClientWrapper.search')
    def test_batch_accuracy_validation(self, mock_search, mock_generate_embedding):
        """Test batch validation across multiple queries from different chapters"""
        # Mock the embedding generation
        mock_generate_embedding.return_value = [0.1, 0.2, 0.3, 0.4, 0.5]

        # Mock search results for different queries
        def mock_search_side_effect(*args, **kwargs):
            query_text = args[0]  # This is a simplification
            if "humanoid robotics" in query_text:
                return [
                    {
                        'id': 'intro_chunk_001',
                        'score': 0.95,
                        'payload': {
                            'text': 'Humanoid robotics combines robotics and AI',
                            'url': 'https://book.example.com/chapter1',
                            'chunk_index': 1
                        }
                    }
                ]
            elif "control" in query_text:
                return [
                    {
                        'id': 'control_chunk_001',
                        'score': 0.92,
                        'payload': {
                            'text': 'Control systems use feedback',
                            'url': 'https://book.example.com/chapter3',
                            'chunk_index': 1
                        }
                    }
                ]
            else:
                return []

        mock_search.side_effect = mock_search_side_effect

        # Create multiple test cases from different chapters
        test_cases = [
            {
                'query_text': "What is humanoid robotics?",
                'expected_chunks': ['intro_chunk_001']
            },
            {
                'query_text': "How do robots control movements?",
                'expected_chunks': ['control_chunk_001']
            },
            {
                'query_text': "Explain sensors in robotics",
                'expected_chunks': ['sensor_chunk_001']
            }
        ]

        # Perform batch validation
        results = self.validator.batch_validate(test_cases)

        # Verify results
        assert len(results) == 3
        for result in results:
            assert result['status'] in ['success', 'error']