"""
Test cases for metadata integrity validation

This module contains tests to validate that metadata associated with
retrieved chunks is correct and complete as required by downstream systems.
"""
import pytest
import os
from unittest.mock import Mock, patch
from src.rag_validation.retrieval_validator import RetrievalValidator
from src.rag_validation.metrics_calculator import MetricsCalculator


class TestMetadataIntegrityValidation:
    """Test class for metadata integrity validation"""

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
    def test_metadata_integrity_valid(self, mock_search, mock_generate_embedding):
        """Test metadata integrity validation with valid metadata"""
        # Mock the embedding generation
        mock_generate_embedding.return_value = [0.1, 0.2, 0.3, 0.4, 0.5]

        # Mock search results with valid metadata
        mock_search.return_value = [
            {
                'id': 'chunk_001',
                'score': 0.9,
                'payload': {
                    'text': 'Valid content for testing',
                    'url': 'https://book.example.com/chapter1/section1',
                    'chunk_index': 1
                }
            },
            {
                'id': 'chunk_002',
                'score': 0.85,
                'payload': {
                    'text': 'Another valid chunk',
                    'url': 'https://book.example.com/chapter1/section2',
                    'chunk_index': 2
                }
            }
        ]

        # Perform metadata integrity validation
        result = self.validator.validate_metadata_integrity(
            query_text="Test metadata query"
        )

        # Assertions
        assert result['is_valid'] is True
        assert result['integrity_score'] == 1.0  # All metadata fields are valid
        assert len(result['metadata_validations']) == 2  # Two chunks validated

        # Check individual validations
        for validation in result['metadata_validations']:
            assert validation['url_valid'] is True
            assert validation['chunk_index_valid'] is True
            assert validation['text_content_valid'] is True

    @patch('src.rag_validation.retrieval_validator.RetrievalValidator._generate_embedding')
    @patch('src.rag_validation.qdrant_client_wrapper.QdrantClientWrapper.search')
    def test_metadata_integrity_invalid_url(self, mock_search, mock_generate_embedding):
        """Test metadata integrity validation with invalid URL"""
        # Mock the embedding generation
        mock_generate_embedding.return_value = [0.1, 0.2, 0.3, 0.4, 0.5]

        # Mock search results with invalid URL
        mock_search.return_value = [
            {
                'id': 'chunk_001',
                'score': 0.9,
                'payload': {
                    'text': 'Valid content',
                    'url': '',  # Invalid - empty URL
                    'chunk_index': 1
                }
            }
        ]

        # Perform metadata integrity validation
        result = self.validator.validate_metadata_integrity(
            query_text="Test invalid URL query"
        )

        # Assertions
        assert result['is_valid'] is False  # Should fail due to invalid URL
        assert result['integrity_score'] < 1.0
        assert len(result['metadata_validations']) == 1

        validation = result['metadata_validations'][0]
        assert validation['url_valid'] is False
        assert validation['chunk_index_valid'] is True
        assert validation['text_content_valid'] is True

    @patch('src.rag_validation.retrieval_validator.RetrievalValidator._generate_embedding')
    @patch('src.rag_validation.qdrant_client_wrapper.QdrantClientWrapper.search')
    def test_metadata_integrity_invalid_chunk_index(self, mock_search, mock_generate_embedding):
        """Test metadata integrity validation with invalid chunk index"""
        # Mock the embedding generation
        mock_generate_embedding.return_value = [0.1, 0.2, 0.3, 0.4, 0.5]

        # Mock search results with invalid chunk index
        mock_search.return_value = [
            {
                'id': 'chunk_001',
                'score': 0.9,
                'payload': {
                    'text': 'Valid content',
                    'url': 'https://book.example.com/chapter1',
                    'chunk_index': -1  # Invalid - negative index
                }
            }
        ]

        # Perform metadata integrity validation
        result = self.validator.validate_metadata_integrity(
            query_text="Test invalid chunk index query"
        )

        # Assertions
        assert result['is_valid'] is False  # Should fail due to invalid chunk index
        assert result['integrity_score'] < 1.0
        assert len(result['metadata_validations']) == 1

        validation = result['metadata_validations'][0]
        assert validation['url_valid'] is True
        assert validation['chunk_index_valid'] is False
        assert validation['text_content_valid'] is True

    @patch('src.rag_validation.retrieval_validator.RetrievalValidator._generate_embedding')
    @patch('src.rag_validation.qdrant_client_wrapper.QdrantClientWrapper.search')
    def test_metadata_integrity_invalid_text_content(self, mock_search, mock_generate_embedding):
        """Test metadata integrity validation with invalid text content"""
        # Mock the embedding generation
        mock_generate_embedding.return_value = [0.1, 0.2, 0.3, 0.4, 0.5]

        # Mock search results with invalid text content
        mock_search.return_value = [
            {
                'id': 'chunk_001',
                'score': 0.9,
                'payload': {
                    'text': '',  # Invalid - empty text
                    'url': 'https://book.example.com/chapter1',
                    'chunk_index': 1
                }
            }
        ]

        # Perform metadata integrity validation
        result = self.validator.validate_metadata_integrity(
            query_text="Test invalid text content query"
        )

        # Assertions
        assert result['is_valid'] is False  # Should fail due to invalid text content
        assert result['integrity_score'] < 1.0
        assert len(result['metadata_validations']) == 1

        validation = result['metadata_validations'][0]
        assert validation['url_valid'] is True
        assert validation['chunk_index_valid'] is True
        assert validation['text_content_valid'] is False

    def test_metadata_integrity_score_calculation(self):
        """Test the metadata integrity score calculation"""
        metrics = MetricsCalculator()

        # Test case: 2 out of 3 fields valid for each chunk
        metadata_results = [
            {'url_valid': True, 'chunk_index_valid': True, 'text_content_valid': False},  # 2/3 valid
            {'url_valid': True, 'chunk_index_valid': False, 'text_content_valid': True},  # 2/3 valid
            {'url_valid': False, 'chunk_index_valid': True, 'text_content_valid': True},  # 2/3 valid
        ]

        integrity_score = metrics.calculate_metadata_integrity_score(metadata_results)
        # Total: 6 valid out of 9 possible -> 6/9 = 0.666...
        expected_score = 6 / 9

        assert abs(integrity_score - expected_score) < 0.001

    def test_empty_metadata_integrity_score(self):
        """Test metadata integrity score with empty results"""
        metrics = MetricsCalculator()

        integrity_score = metrics.calculate_metadata_integrity_score([])
        assert integrity_score == 1.0  # No results means 100% integrity by default

    @patch('src.rag_validation.retrieval_validator.RetrievalValidator._generate_embedding')
    @patch('src.rag_validation.qdrant_client_wrapper.QdrantClientWrapper.search')
    def test_multiple_metadata_scenarios(self, mock_search, mock_generate_embedding):
        """Test metadata validation across multiple scenarios"""
        # Mock the embedding generation
        mock_generate_embedding.return_value = [0.1, 0.2, 0.3, 0.4, 0.5]

        # Scenario 1: Perfect metadata
        mock_search.return_value = [
            {
                'id': 'perfect_chunk_001',
                'score': 0.9,
                'payload': {
                    'text': 'Perfect content',
                    'url': 'https://book.example.com/chapter1/valid',
                    'chunk_index': 1
                }
            }
        ]

        result1 = self.validator.validate_metadata_integrity(
            query_text="Perfect metadata query"
        )
        assert result1['is_valid'] is True
        assert result1['integrity_score'] == 1.0

        # Scenario 2: Mixed validity
        mock_search.return_value = [
            {
                'id': 'mixed_chunk_001',
                'score': 0.8,
                'payload': {
                    'text': 'Valid content',
                    'url': '',  # Invalid URL
                    'chunk_index': 2
                }
            },
            {
                'id': 'mixed_chunk_002',
                'score': 0.75,
                'payload': {
                    'text': '',  # Invalid content
                    'url': 'https://book.example.com/chapter2',
                    'chunk_index': 3
                }
            }
        ]

        result2 = self.validator.validate_metadata_integrity(
            query_text="Mixed validity query"
        )
        assert result2['is_valid'] is False  # Should fail due to metadata issues
        assert result2['integrity_score'] < 1.0  # Not perfect

        # Check individual validations
        validations = result2['metadata_validations']
        assert len(validations) == 2

        # First chunk: URL invalid
        assert validations[0]['url_valid'] is False
        assert validations[0]['text_content_valid'] is True
        assert validations[0]['chunk_index_valid'] is True

        # Second chunk: text content invalid
        assert validations[1]['url_valid'] is True
        assert validations[1]['text_content_valid'] is False
        assert validations[1]['chunk_index_valid'] is True

    @pytest.mark.parametrize("payload,expected_validity", [
        # All valid
        ({
            'text': 'Valid content',
            'url': 'https://example.com',
            'chunk_index': 1
        }, True),
        # Invalid URL
        ({
            'text': 'Valid content',
            'url': '',
            'chunk_index': 1
        }, False),
        # Invalid chunk index
        ({
            'text': 'Valid content',
            'url': 'https://example.com',
            'chunk_index': -5
        }, False),
        # Invalid text content
        ({
            'text': '',
            'url': 'https://example.com',
            'chunk_index': 1
        }, False),
        # Multiple invalid fields
        ({
            'text': '',
            'url': '',
            'chunk_index': -1
        }, False),
    ])
    @patch('src.rag_validation.retrieval_validator.RetrievalValidator._generate_embedding')
    @patch('src.rag_validation.qdrant_client_wrapper.QdrantClientWrapper.search')
    def test_parametrized_metadata_validation(self, mock_search, mock_generate_embedding,
                                              payload, expected_validity):
        """Parametrized test for different metadata validity scenarios"""
        # Mock the embedding generation
        mock_generate_embedding.return_value = [0.1, 0.2, 0.3, 0.4, 0.5]

        # Mock search results with different payloads
        mock_search.return_value = [
            {
                'id': 'test_chunk_001',
                'score': 0.9,
                'payload': payload
            }
        ]

        result = self.validator.validate_metadata_integrity(
            query_text="Parametrized test query"
        )

        assert result['is_valid'] == expected_validity

    @patch('src.rag_validation.retrieval_validator.RetrievalValidator._generate_embedding')
    @patch('src.rag_validation.qdrant_client_wrapper.QdrantClientWrapper.search')
    def test_metadata_completeness_checking(self, mock_search, mock_generate_embedding):
        """Test that all required metadata fields are present and valid"""
        # Mock the embedding generation
        mock_generate_embedding.return_value = [0.1, 0.2, 0.3, 0.4, 0.5]

        # Test with complete metadata
        mock_search.return_value = [
            {
                'id': 'complete_chunk_001',
                'score': 0.9,
                'payload': {
                    'text': 'Complete content',
                    'url': 'https://book.example.com/chapter1/complete',
                    'chunk_index': 1,
                    # Additional fields that should not affect validation
                    'additional_field': 'value'
                }
            }
        ]

        result = self.validator.validate_metadata_integrity(
            query_text="Completeness test query"
        )

        assert result['is_valid'] is True
        assert result['integrity_score'] == 1.0

        # Verify that the validation correctly identified required fields
        validation = result['metadata_validations'][0]
        assert validation['url_valid'] is True
        assert validation['chunk_index_valid'] is True
        assert validation['text_content_valid'] is True

    @patch('src.rag_validation.retrieval_validator.RetrievalValidator._generate_embedding')
    @patch('src.rag_validation.qdrant_client_wrapper.QdrantClientWrapper.search')
    def test_metadata_validation_integration(self, mock_search, mock_generate_embedding):
        """Test metadata validation as part of the broader validation process"""
        # Mock the embedding generation
        mock_generate_embedding.return_value = [0.1, 0.2, 0.3, 0.4, 0.5]

        # Mock search results
        mock_search.return_value = [
            {
                'id': 'integration_chunk_001',
                'score': 0.88,
                'payload': {
                    'text': 'Integration test content',
                    'url': 'https://book.example.com/chapter1/integration',
                    'chunk_index': 1
                }
            }
        ]

        # Test that metadata validation works in the broader context
        metadata_result = self.validator.validate_metadata_integrity(
            query_text="Integration test query"
        )

        assert metadata_result['is_valid'] is True
        assert metadata_result['integrity_score'] == 1.0
        assert 'metadata_validations' in metadata_result
        assert len(metadata_result['metadata_validations']) == 1

        # Verify the validation details
        validation = metadata_result['metadata_validations'][0]
        assert all([
            validation['url_valid'],
            validation['chunk_index_valid'],
            validation['text_content_valid']
        ])

    @patch('src.rag_validation.retrieval_validator.RetrievalValidator._generate_embedding')
    @patch('src.rag_validation.qdrant_client_wrapper.QdrantClientWrapper.search')
    def test_comprehensive_metadata_validation_across_chapters(self, mock_search, mock_generate_embedding):
        """Test comprehensive metadata validation across multiple book chapters"""
        # Mock the embedding generation
        mock_generate_embedding.return_value = [0.1, 0.2, 0.3, 0.4, 0.5]

        # Test Chapter 1: Introduction
        mock_search.return_value = [
            {
                'id': 'ch1_chunk_001',
                'score': 0.92,
                'payload': {
                    'text': 'Introduction to humanoid robotics concepts',
                    'url': 'https://book.example.com/chapter1/intro',
                    'chunk_index': 1
                }
            },
            {
                'id': 'ch1_chunk_002',
                'score': 0.88,
                'payload': {
                    'text': 'Key principles of humanoid design',
                    'url': 'https://book.example.com/chapter1/principles',
                    'chunk_index': 2
                }
            }
        ]

        ch1_result = self.validator.validate_metadata_integrity(
            query_text="What are the basics of humanoid robotics?"
        )
        assert ch1_result['is_valid'] is True
        assert ch1_result['integrity_score'] == 1.0
        assert all(v['url_valid'] for v in ch1_result['metadata_validations'])
        assert all(v['chunk_index_valid'] for v in ch1_result['metadata_validations'])
        assert all(v['text_content_valid'] for v in ch1_result['metadata_validations'])

        # Test Chapter 2: Design
        mock_search.return_value = [
            {
                'id': 'ch2_chunk_001',
                'score': 0.90,
                'payload': {
                    'text': 'Design considerations for humanoid robots',
                    'url': 'https://book.example.com/chapter2/design',
                    'chunk_index': 1
                }
            },
            {
                'id': 'ch2_chunk_002',
                'score': 0.85,
                'payload': {
                    'text': 'Structural components and materials',
                    'url': 'https://book.example.com/chapter2/structure',
                    'chunk_index': 2
                }
            }
        ]

        ch2_result = self.validator.validate_metadata_integrity(
            query_text="How are humanoid robots designed?"
        )
        assert ch2_result['is_valid'] is True
        assert ch2_result['integrity_score'] == 1.0

        # Test Chapter 3: Control Systems
        mock_search.return_value = [
            {
                'id': 'ch3_chunk_001',
                'score': 0.94,
                'payload': {
                    'text': 'Control systems for humanoid locomotion',
                    'url': 'https://book.example.com/chapter3/control',
                    'chunk_index': 1
                }
            },
            {
                'id': 'ch3_chunk_002',
                'score': 0.89,
                'payload': {
                    'text': 'Feedback mechanisms and sensors',
                    'url': 'https://book.example.com/chapter3/feedback',
                    'chunk_index': 2
                }
            },
            {
                'id': 'ch3_chunk_003',
                'score': 0.82,
                'payload': {
                    'text': 'Balance and stability algorithms',
                    'url': 'https://book.example.com/chapter3/balance',
                    'chunk_index': 3
                }
            }
        ]

        ch3_result = self.validator.validate_metadata_integrity(
            query_text="How do humanoid robots maintain balance?"
        )
        assert ch3_result['is_valid'] is True
        assert ch3_result['integrity_score'] == 1.0

        # Test Chapter 4: Applications
        mock_search.return_value = [
            {
                'id': 'ch4_chunk_001',
                'score': 0.87,
                'payload': {
                    'text': 'Applications in healthcare and assistance',
                    'url': 'https://book.example.com/chapter4/healthcare',
                    'chunk_index': 1
                }
            }
        ]

        ch4_result = self.validator.validate_metadata_integrity(
            query_text="What are the applications of humanoid robots?"
        )
        assert ch4_result['is_valid'] is True
        assert ch4_result['integrity_score'] == 1.0

        # Aggregate results across all chapters
        all_results = [ch1_result, ch2_result, ch3_result, ch4_result]
        total_chunks = sum(r['total_chunks_count'] for r in all_results)
        invalid_chunks = sum(r['invalid_chunks_count'] for r in all_results)

        # Overall validation: no invalid chunks across all chapters
        assert invalid_chunks == 0, f"Found {invalid_chunks} invalid chunks across {total_chunks} total chunks"
        assert total_chunks == 8  # 2+2+3+1 chunks across 4 chapters

    @patch('src.rag_validation.retrieval_validator.RetrievalValidator._generate_embedding')
    @patch('src.rag_validation.qdrant_client_wrapper.QdrantClientWrapper.search')
    def test_metadata_validation_with_mixed_quality_chunks(self, mock_search, mock_generate_embedding):
        """Test metadata validation when some chunks have good metadata and others have issues"""
        # Mock the embedding generation
        mock_generate_embedding.return_value = [0.1, 0.2, 0.3, 0.4, 0.5]

        # Mock search results with mixed metadata quality
        mock_search.return_value = [
            {
                'id': 'good_chunk_001',
                'score': 0.9,
                'payload': {
                    'text': 'Good content with valid metadata',
                    'url': 'https://book.example.com/chapter1/good',
                    'chunk_index': 1
                }
            },
            {
                'id': 'bad_chunk_001',
                'score': 0.7,
                'payload': {
                    'text': '',  # Invalid - empty content
                    'url': 'https://book.example.com/chapter1/bad',  # Valid URL
                    'chunk_index': 2
                }
            },
            {
                'id': 'bad_chunk_002',
                'score': 0.65,
                'payload': {
                    'text': 'Content with invalid index',
                    'url': 'https://book.example.com/chapter1/also_bad',  # Valid URL
                    'chunk_index': -1  # Invalid index
                }
            }
        ]

        result = self.validator.validate_metadata_integrity(
            query_text="Mixed quality metadata test"
        )

        # Should fail overall since not all chunks have valid metadata
        assert result['is_valid'] is False
        assert result['integrity_score'] < 1.0  # Less than 100% due to invalid chunks
        assert result['invalid_chunks_count'] == 2  # 2 invalid chunks out of 3
        assert result['total_chunks_count'] == 3

        # Verify specific validations
        validations = result['metadata_validations']
        assert len(validations) == 3

        # First chunk should be valid
        assert validations[0]['chunk_id'] == 'good_chunk_001'
        assert all([validations[0]['url_valid'], validations[0]['chunk_index_valid'], validations[0]['text_content_valid']])

        # Second chunk should be invalid (text content)
        assert validations[1]['chunk_id'] == 'bad_chunk_001'
        assert not validations[1]['text_content_valid']
        assert validations[1]['url_valid']  # URL is valid
        assert validations[1]['chunk_index_valid']  # Index is valid

        # Third chunk should be invalid (chunk index)
        assert validations[2]['chunk_id'] == 'bad_chunk_002'
        assert not validations[2]['chunk_index_valid']
        assert validations[2]['url_valid']  # URL is valid
        assert validations[2]['text_content_valid']  # Text is valid