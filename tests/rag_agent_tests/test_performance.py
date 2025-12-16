"""
Performance Tests for RAG Agent Backend

This module contains performance tests to ensure the RAG agent backend meets
the < 5 second response time requirement.
"""
import time
import pytest
from unittest.mock import Mock, patch
import os
from src.rag_agent.agent.rag_agent import RAGAgent


@pytest.fixture
def mock_qdrant_client():
    """Mock Qdrant client for testing"""
    return Mock()


@pytest.fixture
def mock_embedding_generator():
    """Mock embedding generator for testing"""
    return Mock()


def test_response_time_under_5_seconds(mock_qdrant_client, mock_embedding_generator):
    """Test that response time is under 5 seconds"""
    with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"}):
        agent = RAGAgent(
            openai_api_key="test-key",
            qdrant_client_wrapper=mock_qdrant_client,
            embedding_generator=mock_embedding_generator
        )

        # Mock the OpenAI client call to simulate a realistic API response time
        with patch.object(agent.client.chat.completions, 'create') as mock_create:
            mock_response = Mock()
            mock_response.choices = [Mock()]
            mock_response.choices[0].message = Mock()
            mock_response.choices[0].message.content = "This is a test response to the question."
            mock_create.return_value = mock_response

            # Mock retrieve_chunks to return some results
            agent.retrieve_chunks = Mock(return_value=[
                {
                    'chunk_id': 'test_chunk',
                    'text': 'This is test content for performance testing.',
                    'url': 'https://example.com',
                    'chunk_index': 1,
                    'similarity_score': 0.8
                }
            ])

            # Record start time
            start_time = time.time()

            # Call the answer_question method
            answer, confidence, sources, timing_info = agent.answer_question("Test question for performance")

            # Calculate total time
            total_time = time.time() - start_time

            # Assert that the total time is under 5 seconds
            assert total_time < 5.0, f"Response time was {total_time:.2f}s, which exceeds 5 seconds"
            assert total_time * 1000 == pytest.approx(timing_info['total_processing_time_ms'], abs=100)  # Allow 100ms tolerance for timing differences


def test_performance_with_multiple_questions(mock_qdrant_client, mock_embedding_generator):
    """Test performance with multiple questions to ensure consistent response times"""
    with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"}):
        agent = RAGAgent(
            openai_api_key="test-key",
            qdrant_client_wrapper=mock_qdrant_client,
            embedding_generator=mock_embedding_generator
        )

        # Mock the OpenAI client call
        with patch.object(agent.client.chat.completions, 'create') as mock_create:
            mock_response = Mock()
            mock_response.choices = [Mock()]
            mock_response.choices[0].message = Mock()
            mock_response.choices[0].message.content = "This is a test response to the question."
            mock_create.return_value = mock_response

            # Mock retrieve_chunks to return some results
            agent.retrieve_chunks = Mock(return_value=[
                {
                    'chunk_id': 'test_chunk',
                    'text': 'This is test content for performance testing.',
                    'url': 'https://example.com',
                    'chunk_index': 1,
                    'similarity_score': 0.8
                }
            ])

            questions = [
                "What is humanoid robotics?",
                "Explain bipedal locomotion.",
                "How do robots use sensors?",
                "What are the key principles of humanoid robotics?",
                "Describe the applications of humanoid robots."
            ]

            max_response_time = 0
            for question in questions:
                start_time = time.time()
                answer, confidence, sources, timing_info = agent.answer_question(question)
                response_time = time.time() - start_time

                assert response_time < 5.0, f"Response time for '{question}' was {response_time:.2f}s, which exceeds 5 seconds"
                max_response_time = max(max_response_time, response_time)

            print(f"Maximum response time across all questions: {max_response_time:.2f}s")


def test_timing_consistency(mock_qdrant_client, mock_embedding_generator):
    """Test that timing measurements are consistent and accurate"""
    with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"}):
        agent = RAGAgent(
            openai_api_key="test-key",
            qdrant_client_wrapper=mock_qdrant_client,
            embedding_generator=mock_embedding_generator
        )

        # Mock the OpenAI client call with a simulated delay
        def mock_create_with_delay(*args, **kwargs):
            time.sleep(0.1)  # Simulate 100ms processing time
            mock_response = Mock()
            mock_response.choices = [Mock()]
            mock_response.choices[0].message = Mock()
            mock_response.choices[0].message.content = "This is a test response to the question."
            return mock_response

        agent.client.chat.completions.create = mock_create_with_delay

        # Mock retrieve_chunks to return some results
        agent.retrieve_chunks = Mock(return_value=[
            {
                'chunk_id': 'test_chunk',
                'text': 'This is test content for performance testing.',
                'url': 'https://example.com',
                'chunk_index': 1,
                'similarity_score': 0.8
            }
        ])

        answer, confidence, sources, timing_info = agent.answer_question("Test question for timing consistency")

        # Check that the timing info contains expected keys
        assert 'total_processing_time_ms' in timing_info
        assert 'retrieval_time_ms' in timing_info
        assert 'generation_time_ms' in timing_info
        assert 'context_build_time_ms' in timing_info
        assert 'unanswerable_check_time_ms' in timing_info

        # The generation time should be at least 100ms (the simulated delay)
        assert timing_info['generation_time_ms'] >= 100