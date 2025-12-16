"""
Tests for RAG Agent Question Answering

This module contains tests for the RAG agent's question answering functionality.
"""
import pytest
import os
from unittest.mock import Mock, patch
from src.rag_agent.agent.rag_agent import RAGAgent
from src.rag_agent.retrieval.qdrant_client_wrapper import QdrantClientWrapper
from src.rag_agent.retrieval.embedding_generator import EmbeddingGenerator


@pytest.fixture
def mock_qdrant_client():
    """Mock Qdrant client for testing"""
    return Mock(spec=QdrantClientWrapper)


@pytest.fixture
def mock_embedding_generator():
    """Mock embedding generator for testing"""
    return Mock(spec=EmbeddingGenerator)


@pytest.fixture
def sample_chunks():
    """Sample chunks for testing"""
    return [
        {
            'id': 'chunk_001',
            'payload': {
                'text': 'Humanoid robotics is a branch of robotics that focuses on creating robots with human-like characteristics.',
                'url': 'https://example.com/humanoid-robotics',
                'chunk_index': 1
            },
            'score': 0.9
        },
        {
            'id': 'chunk_002',
            'payload': {
                'text': 'Bipedal locomotion is a key challenge in humanoid robotics, requiring complex control algorithms.',
                'url': 'https://example.com/bipedal-locomotion',
                'chunk_index': 2
            },
            'score': 0.85
        }
    ]


def test_rag_agent_initialization(mock_qdrant_client, mock_embedding_generator):
    """Test RAG agent initialization"""
    with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"}):
        agent = RAGAgent(
            openai_api_key="test-key",
            qdrant_client_wrapper=mock_qdrant_client,
            embedding_generator=mock_embedding_generator
        )

        assert agent is not None
        assert agent.model == "gpt-4o-mini"
        assert agent.max_retrieved_chunks == 10


def test_retrieve_chunks_success(mock_qdrant_client, mock_embedding_generator, sample_chunks):
    """Test successful chunk retrieval"""
    # Configure mocks
    mock_embedding_generator.generate_single.return_value = [0.1, 0.2, 0.3]
    mock_qdrant_client.search.return_value = sample_chunks

    with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"}):
        agent = RAGAgent(
            openai_api_key="test-key",
            qdrant_client_wrapper=mock_qdrant_client,
            embedding_generator=mock_embedding_generator
        )

        chunks = agent.retrieve_chunks("What is humanoid robotics?")

        assert len(chunks) == 2
        assert chunks[0]['chunk_id'] == 'chunk_001'
        assert 'humanoid robotics' in chunks[0]['text'].lower()


def test_answer_question_basic(mock_qdrant_client, mock_embedding_generator):
    """Test basic answer question functionality"""
    # Configure mocks
    mock_embedding_generator.generate_single.return_value = [0.1, 0.2, 0.3]
    mock_qdrant_client.search.return_value = []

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
            mock_response.choices[0].message.content = "Test answer"
            mock_create.return_value = mock_response

            # Test the answer_question method (should now return 4 values)
            answer, confidence, sources, timing_info = agent.answer_question("Test question")

            assert answer == "Test answer"
            assert isinstance(confidence, float)
            assert isinstance(sources, list)
            assert isinstance(timing_info, dict)
            assert 'total_processing_time_ms' in timing_info


def test_is_unanswerable_question():
    """Test unanswerable question detection"""
    with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"}):
        agent = RAGAgent(
            openai_api_key="test-key",
            qdrant_client_wrapper=Mock(),
            embedding_generator=Mock()
        )

        unanswerable_questions = [
            "What is the capital of Mars?",
            "How do I bake a chocolate cake?",
            "What is your personal opinion on pizza?"
        ]

        for question in unanswerable_questions:
            assert agent._is_unanswerable_question(question)


def test_calculate_confidence():
    """Test confidence calculation"""
    with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"}):
        agent = RAGAgent(
            openai_api_key="test-key",
            qdrant_client_wrapper=Mock(),
            embedding_generator=Mock()
        )

        # Test with good answer and high similarity chunks
        answer = "Humanoid robotics is a branch of robotics..."
        chunks = [
            {
                'chunk_id': 'chunk_001',
                'text': 'Humanoid robotics is a branch of robotics...',
                'url': 'https://example.com',
                'chunk_index': 1,
                'similarity_score': 0.9
            }
        ]

        confidence = agent._calculate_confidence(answer, chunks)
        assert 0.0 <= confidence <= 1.0


def test_answer_question_with_params(mock_qdrant_client, mock_embedding_generator):
    """Test answer_question method with parameters"""
    # Configure mocks
    mock_embedding_generator.generate_single.return_value = [0.1, 0.2, 0.3]
    mock_qdrant_client.search.return_value = []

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
            mock_response.choices[0].message.content = "Test answer"
            mock_create.return_value = mock_response

            # Test with custom parameters
            answer, confidence, sources, timing_info = agent.answer_question(
                "Test question",
                max_tokens=500,
                temperature=0.5
            )

            # Verify that the OpenAI API was called with the correct parameters
            mock_create.assert_called_once()
            call_args = mock_create.call_args
            assert call_args[1]['max_tokens'] == 500
            assert call_args[1]['temperature'] == 0.5


def test_build_context():
    """Test context building from chunks"""
    with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"}):
        agent = RAGAgent(
            openai_api_key="test-key",
            qdrant_client_wrapper=Mock(),
            embedding_generator=Mock()
        )

        chunks = [
            {
                'chunk_id': 'chunk_001',
                'text': 'Sample text content',
                'url': 'https://example.com',
                'chunk_index': 1,
                'similarity_score': 0.9
            }
        ]

        context = agent._build_context(chunks)
        assert 'Sample text content' in context
        assert 'https://example.com' in context
        assert 'chunk_001' in context


def test_truncate_context():
    """Test context truncation"""
    with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"}):
        agent = RAGAgent(
            openai_api_key="test-key",
            qdrant_client_wrapper=Mock(),
            embedding_generator=Mock()
        )

        long_context = "A" * 5000  # Longer than max_context_length
        truncated = agent._truncate_context(long_context, 1000)
        assert len(truncated) == 1000

        short_context = "A" * 100  # Shorter than limit
        not_truncated = agent._truncate_context(short_context, 1000)
        assert len(not_truncated) == 100


def test_calculate_confidence_with_no_sources():
    """Test confidence calculation with no sources"""
    with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"}):
        agent = RAGAgent(
            openai_api_key="test-key",
            qdrant_client_wrapper=Mock(),
            embedding_generator=Mock()
        )

        confidence = agent._calculate_confidence("Some answer", [])
        assert confidence == 0.1


def test_calculate_confidence_unanswerable():
    """Test confidence calculation for unanswerable responses"""
    with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"}):
        agent = RAGAgent(
            openai_api_key="test-key",
            qdrant_client_wrapper=Mock(),
            embedding_generator=Mock()
        )

        sources = [Mock()]
        sources[0].similarity_score = 0.9

        confidence = agent._calculate_confidence("I cannot answer this question based on the available information.", sources)
        assert confidence == 0.1


def test_is_unanswerable_question_positive():
    """Test positive cases for unanswerable question detection"""
    with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"}):
        agent = RAGAgent(
            openai_api_key="test-key",
            qdrant_client_wrapper=Mock(),
            embedding_generator=Mock()
        )

        unanswerable_questions = [
            "What is the capital of Mars?",
            "How do I bake a chocolate cake?",
            "Personal opinion on pizza?"
        ]

        for question in unanswerable_questions:
            assert agent._is_unanswerable_question(question)


def test_is_unanswerable_question_negative():
    """Test negative cases for unanswerable question detection"""
    with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"}):
        agent = RAGAgent(
            openai_api_key="test-key",
            qdrant_client_wrapper=Mock(),
            embedding_generator=Mock()
        )

        answerable_questions = [
            "What is humanoid robotics?",
            "Explain bipedal locomotion",
            "How do robots use sensors?"
        ]

        for question in answerable_questions:
            assert not agent._is_unanswerable_question(question)


def test_answer_question_error_handling():
    """Test error handling in answer_question method"""
    with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"}):
        agent = RAGAgent(
            openai_api_key="test-key",
            qdrant_client_wrapper=Mock(),
            embedding_generator=Mock()
        )

        # Mock the OpenAI client to raise an exception
        agent.client = Mock()
        agent.client.chat = Mock()
        agent.client.chat.completions = Mock()
        agent.client.chat.completions.create = Mock(side_effect=Exception("API Error"))

        # Mock retrieve_chunks to return some chunks so we get to the OpenAI call
        agent.retrieve_chunks = Mock(return_value=[
            {
                'chunk_id': 'test_chunk',
                'text': 'test text',
                'url': 'test_url',
                'chunk_index': 1,
                'similarity_score': 0.8
            }
        ])

        answer, confidence, sources, timing_info = agent.answer_question("Test question")

        assert "An error occurred while generating the answer" in answer
        assert confidence == 0.1
        assert len(sources) == 0
        assert isinstance(timing_info, dict)