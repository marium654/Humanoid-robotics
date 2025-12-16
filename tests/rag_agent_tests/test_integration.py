"""
End-to-End Integration Tests for RAG Agent Backend

This module contains end-to-end integration tests for the complete RAG flow,
testing the entire pipeline from API request to response.
"""
import pytest
import asyncio
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch, MagicMock
import os
import sys
from pathlib import Path

# Add the src directory to the path so we can import the modules
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.rag_agent.main import app
from src.rag_agent.agent.rag_agent import RAGAgent
from src.rag_agent.retrieval.qdrant_client_wrapper import QdrantClientWrapper
from src.rag_agent.retrieval.embedding_generator import EmbeddingGenerator


@pytest.fixture
def client():
    """Create a test client for the FastAPI app"""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def mock_agent():
    """Mock RAG agent for testing"""
    with patch('src.rag_agent.api.routes.ask.rag_agent') as mock:
        mock_agent = Mock(spec=RAGAgent)
        mock_agent.model = "gpt-4o-mini"
        mock.return_value = mock_agent
        yield mock_agent


def test_end_to_end_ask_flow_success(client, mock_agent):
    """Test the complete end-to-end flow for the /ask endpoint"""
    # Mock the answer_question method to return a successful response
    mock_agent.answer_question.return_value = (
        "This is a test answer to the question about humanoid robotics.",
        0.85,
        [],
        {
            'retrieval_time_ms': 200.0,
            'generation_time_ms': 800.0,
            'context_build_time_ms': 50.0,
            'unanswerable_check_time_ms': 5.0,
            'total_processing_time_ms': 1055.0
        }
    )

    # Mock the global rag_agent variable
    with patch('src.rag_agent.api.routes.ask.rag_agent', mock_agent):
        # Make a request to the /ask endpoint
        response = client.post(
            "/api/v1/ask",
            json={
                "question": "What are the key principles of humanoid robotics?",
                "max_tokens": 500,
                "temperature": 0.7
            }
        )

        # Verify the response
        assert response.status_code == 200
        data = response.json()

        # Check that the response has the expected structure
        assert "answer_id" in data
        assert "answer" in data
        assert "confidence_score" in data
        assert "sources" in data
        assert "metadata" in data
        assert "timestamp" in data

        # Check the answer content
        assert "test answer" in data["answer"]
        assert 0.8 == pytest.approx(data["confidence_score"], abs=0.1)

        # Check the metadata
        metadata = data["metadata"]
        assert "retrieval_time_ms" in metadata
        assert "agent_processing_time_ms" in metadata
        assert "total_processing_time_ms" in metadata
        assert "retrieved_chunks_count" in metadata
        assert "model_used" in metadata


def test_end_to_end_ask_flow_with_sources(client, mock_agent):
    """Test the complete end-to-end flow with sources in the response"""
    from src.rag_agent.api.models.response_models import Source

    # Create mock sources
    mock_sources = [
        Source(chunk_id="chunk_001", url="https://example.com/doc1", similarity_score=0.9),
        Source(chunk_id="chunk_002", url="https://example.com/doc2", similarity_score=0.85)
    ]

    # Mock the answer_question method to return a response with sources
    mock_agent.answer_question.return_value = (
        "This is a test answer based on the provided sources.",
        0.9,
        mock_sources,
        {
            'retrieval_time_ms': 150.0,
            'generation_time_ms': 600.0,
            'context_build_time_ms': 30.0,
            'unanswerable_check_time_ms': 2.0,
            'total_processing_time_ms': 782.0
        }
    )

    # Mock the global rag_agent variable
    with patch('src.rag_agent.api.routes.ask.rag_agent', mock_agent):
        # Make a request to the /ask endpoint
        response = client.post(
            "/api/v1/ask",
            json={
                "question": "What is bipedal locomotion in humanoid robots?",
                "max_tokens": 500,
                "temperature": 0.5
            }
        )

        # Verify the response
        assert response.status_code == 200
        data = response.json()

        # Check that sources are included in the response
        assert len(data["sources"]) == 2
        assert data["sources"][0]["chunk_id"] == "chunk_001"
        assert data["sources"][1]["chunk_id"] == "chunk_002"
        assert data["sources"][0]["similarity_score"] == 0.9
        assert data["sources"][1]["similarity_score"] == 0.85


def test_end_to_end_ask_flow_validation_error(client):
    """Test the end-to-end flow with validation errors"""
    # Make a request with an empty question (should fail validation)
    response = client.post(
        "/api/v1/ask",
        json={
            "question": "",
            "max_tokens": 500,
            "temperature": 0.7
        }
    )

    # Verify that we get a validation error
    assert response.status_code == 422  # Unprocessable Entity for validation errors


def test_end_to_end_ask_flow_short_question(client):
    """Test the end-to-end flow with a question that's too short"""
    # Make a request with a very short question (should fail validation)
    response = client.post(
        "/api/v1/ask",
        json={
            "question": "Hi",
            "max_tokens": 500,
            "temperature": 0.7
        }
    )

    # Verify that we get a validation error
    assert response.status_code == 400  # Bad Request for short questions


def test_ask_ready_endpoint(client):
    """Test the /ask/ready endpoint"""
    # Mock the global rag_agent variable
    with patch('src.rag_agent.api.routes.ask.rag_agent') as mock:
        mock.model = "gpt-4o-mini"

        response = client.get("/api/v1/ask/ready")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ready"
        assert data["model"] == "gpt-4o-mini"


def test_ask_ready_endpoint_not_initialized(client):
    """Test the /ask/ready endpoint when agent is not initialized"""
    # Mock the global rag_agent variable to be None
    with patch('src.rag_agent.api.routes.ask.rag_agent', None):
        response = client.get("/api/v1/ask/ready")
        assert response.status_code == 200  # 200 OK but with status "not_ready"
        data = response.json()
        assert data["status"] == "not_ready"
        assert "RAG agent not initialized" in data["message"]