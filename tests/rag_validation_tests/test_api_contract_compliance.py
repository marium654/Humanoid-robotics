"""
API Contract Compliance Tests for RAG Retrieval Validation Service

This module contains tests to verify that the API endpoints comply
with the contract defined in specs/2-rag-retrieval-validation/contracts/validation-api.yaml
"""
import pytest
import requests
import json
from typing import Dict, Any
import time
import os

# Base URL for the API - use environment variable or default to localhost
BASE_URL = os.getenv("VALIDATION_API_URL", "http://localhost:8000")


def test_validate_retrieval_endpoint_contract():
    """Test that /validate/retrieval endpoint complies with contract"""
    # Test data based on contract specification
    test_payload = {
        "query_text": "What are the key principles of humanoid robotics?",
        "top_k": 5,
        "expected_chunks": ["chunk_001", "chunk_005", "chunk_012"]
    }

    response = requests.post(f"{BASE_URL}/validate/retrieval", json=test_payload)

    # Check status code
    assert response.status_code == 200, f"Expected status 200, got {response.status_code}"

    # Parse response
    data = response.json()

    # Check required fields in response based on contract
    assert "query_id" in data, "Response must contain query_id"
    assert "retrieved_chunks" in data, "Response must contain retrieved_chunks"
    assert "retrieval_time_ms" in data, "Response must contain retrieval_time_ms"
    assert "accuracy_metrics" in data, "Response must contain accuracy_metrics"
    assert "is_valid" in data, "Response must contain is_valid"
    assert "validation_threshold" in data, "Response must contain validation_threshold"

    # Check structure of accuracy_metrics
    accuracy_metrics = data["accuracy_metrics"]
    assert "precision_at_k" in accuracy_metrics, "accuracy_metrics must contain precision_at_k"
    assert "recall_at_k" in accuracy_metrics, "accuracy_metrics must contain recall_at_k"
    assert "top_k_accuracy" in accuracy_metrics, "accuracy_metrics must contain top_k_accuracy"

    # Check structure of retrieved_chunks
    retrieved_chunks = data["retrieved_chunks"]
    if retrieved_chunks:  # If there are retrieved chunks
        chunk = retrieved_chunks[0]
        assert "chunk_id" in chunk, "Each chunk must contain chunk_id"
        assert "text" in chunk, "Each chunk must contain text"
        assert "url" in chunk, "Each chunk must contain url"
        assert "chunk_index" in chunk, "Each chunk must contain chunk_index"
        assert "similarity_score" in chunk, "Each chunk must contain similarity_score"


def test_validate_retrieval_endpoint_error_response():
    """Test that /validate/retrieval endpoint returns proper error response for invalid input"""
    # Test with empty query text
    test_payload = {
        "query_text": "",  # Empty query should cause error
        "top_k": 5
    }

    response = requests.post(f"{BASE_URL}/validate/retrieval", json=test_payload)

    # Check that we get an error response
    assert response.status_code in [400, 422, 500], f"Expected error status, got {response.status_code}"

    # Parse response
    data = response.json()

    # Check error response structure based on contract
    assert "error" in data, "Error response must contain error field"
    assert "message" in data, "Error response must contain message field"


def test_validate_metrics_endpoint_contract():
    """Test that /validate/metrics endpoint complies with contract"""
    response = requests.get(f"{BASE_URL}/validate/metrics")

    # Check status code
    assert response.status_code == 200, f"Expected status 200, got {response.status_code}"

    # Parse response
    data = response.json()

    # Check required fields in response based on contract
    assert "timestamp" in data, "Response must contain timestamp"
    assert "total_queries_tested" in data, "Response must contain total_queries_tested"
    assert "accuracy_rate" in data, "Response must contain accuracy_rate"
    assert "avg_latency_ms" in data, "Response must contain avg_latency_ms"
    assert "metadata_integrity_rate" in data, "Response must contain metadata_integrity_rate"
    assert "passed_validation" in data, "Response must contain passed_validation"
    assert "validation_threshold" in data, "Response must contain validation_threshold"


def test_validate_batch_endpoint_contract():
    """Test that /validate/batch endpoint complies with contract"""
    # Test data based on contract specification
    test_payload = {
        "test_cases": [
            {
                "query_text": "What are the key principles of humanoid robotics?",
                "expected_chunks": ["chunk_001", "chunk_005", "chunk_012"],
                "top_k": 5
            }
        ],
        "test_category": "accuracy"
    }

    response = requests.post(f"{BASE_URL}/validate/batch", json=test_payload)

    # Check status code
    assert response.status_code == 200, f"Expected status 200, got {response.status_code}"

    # Parse response
    data = response.json()

    # Check required fields in response based on contract
    assert "batch_id" in data, "Response must contain batch_id"
    assert "total_tests" in data, "Response must contain total_tests"
    assert "passed_tests" in data, "Response must contain passed_tests"
    assert "failed_tests" in data, "Response must contain failed_tests"
    assert "pass_rate" in data, "Response must contain pass_rate"
    assert "batch_results" in data, "Response must contain batch_results"
    assert "summary_metrics" in data, "Response must contain summary_metrics"

    # Check structure of summary_metrics
    summary_metrics = data["summary_metrics"]
    assert "overall_accuracy" in summary_metrics, "summary_metrics must contain overall_accuracy"
    assert "avg_latency_ms" in summary_metrics, "summary_metrics must contain avg_latency_ms"
    assert "p95_latency_ms" in summary_metrics, "summary_metrics must contain p95_latency_ms"


def test_validate_status_endpoint_contract():
    """Test that /validate/status endpoint complies with contract"""
    response = requests.get(f"{BASE_URL}/validate/status")

    # Check status code
    assert response.status_code == 200, f"Expected status 200, got {response.status_code}"

    # Parse response
    data = response.json()

    # Check required fields in response based on contract
    assert "status" in data, "Response must contain status"
    assert "timestamp" in data, "Response must contain timestamp"
    assert "dependencies" in data, "Response must contain dependencies"

    # Check dependencies structure
    dependencies = data["dependencies"]
    assert "qdrant" in dependencies, "dependencies must contain qdrant"
    assert "cohere_api" in dependencies, "dependencies must contain cohere_api"


def test_health_endpoint_contract():
    """Test that /health endpoint returns proper response"""
    response = requests.get(f"{BASE_URL}/health")

    # Check status code
    assert response.status_code == 200, f"Expected status 200, got {response.status_code}"

    # Parse response
    data = response.json()

    # Check required fields
    assert "status" in data, "Response must contain status"
    assert data["status"] == "healthy", "Status should be 'healthy'"


def test_retrieval_performance_requirements():
    """Test that retrieval meets performance requirements (<200ms)"""
    # Test data
    test_payload = {
        "query_text": "What are the key principles of humanoid robotics?",
        "top_k": 3
    }

    start_time = time.time()
    response = requests.post(f"{BASE_URL}/validate/retrieval", json=test_payload)
    end_time = time.time()

    # Calculate total time including network overhead
    total_time_ms = (end_time - start_time) * 1000

    # Check that the response itself is valid
    assert response.status_code == 200, f"Expected status 200, got {response.status_code}"

    data = response.json()

    # The API should report retrieval time under 200ms as per contract
    api_reported_time = data.get("retrieval_time_ms", float('inf'))
    assert api_reported_time < 200.0, f"Retrieval time {api_reported_time}ms exceeds 200ms requirement"

    # Additionally, overall request time should be reasonable
    assert total_time_ms < 1000.0, f"Total request time {total_time_ms}ms seems excessive"


def test_accuracy_threshold_validation():
    """Test that accuracy validation works according to contract"""
    # Test with a query and expected chunks to validate accuracy
    test_payload = {
        "query_text": "What are the key principles of humanoid robotics?",
        "top_k": 5,
        "expected_chunks": ["chunk_001", "chunk_002", "chunk_003"]  # Using example chunk IDs
    }

    response = requests.post(f"{BASE_URL}/validate/retrieval", json=test_payload)

    assert response.status_code == 200, f"Expected status 200, got {response.status_code}"

    data = response.json()

    # Check that accuracy metrics are provided when expected chunks are given
    accuracy_metrics = data["accuracy_metrics"]
    assert isinstance(accuracy_metrics["precision_at_k"], (int, float)), "precision_at_k should be numeric"
    assert isinstance(accuracy_metrics["recall_at_k"], (int, float)), "recall_at_k should be numeric"
    assert isinstance(accuracy_metrics["top_k_accuracy"], (int, float)), "top_k_accuracy should be numeric"

    # Validate that accuracy values are in valid range [0, 1]
    assert 0.0 <= accuracy_metrics["precision_at_k"] <= 1.0, "precision_at_k should be between 0 and 1"
    assert 0.0 <= accuracy_metrics["recall_at_k"] <= 1.0, "recall_at_k should be between 0 and 1"
    assert 0.0 <= accuracy_metrics["top_k_accuracy"] <= 1.0, "top_k_accuracy should be between 0 and 1"


def test_batch_validation_completeness():
    """Test that batch validation processes all test cases"""
    # Test with multiple test cases
    test_payload = {
        "test_cases": [
            {
                "query_text": "What are the key principles of humanoid robotics?",
                "expected_chunks": ["chunk_001"],
                "top_k": 3
            },
            {
                "query_text": "How does ROS 2 work in robotics?",
                "expected_chunks": ["chunk_002"],
                "top_k": 3
            }
        ],
        "test_category": "accuracy"
    }

    response = requests.post(f"{BASE_URL}/validate/batch", json=test_payload)

    assert response.status_code == 200, f"Expected status 200, got {response.status_code}"

    data = response.json()

    # Check that all test cases were processed
    assert data["total_tests"] == 2, f"Expected 2 total tests, got {data['total_tests']}"
    assert len(data["batch_results"]) == 2, f"Expected 2 batch results, got {len(data['batch_results'])}"

    # Check that results are properly structured
    for result in data["batch_results"]:
        assert "query_id" in result, "Each batch result must contain query_id"
        assert "is_valid" in result, "Each batch result must contain is_valid"
        assert "accuracy" in result, "Each batch result must contain accuracy"
        assert "latency_ms" in result, "Each batch result must contain latency_ms"


def test_metadata_integrity_validation():
    """Test that retrieved chunks have proper metadata as required by contract"""
    test_payload = {
        "query_text": "What are the key principles of humanoid robotics?",
        "top_k": 3
    }

    response = requests.post(f"{BASE_URL}/validate/retrieval", json=test_payload)

    assert response.status_code == 200, f"Expected status 200, got {response.status_code}"

    data = response.json()

    # Check that retrieved chunks have required metadata fields
    for chunk in data["retrieved_chunks"]:
        assert isinstance(chunk["chunk_id"], str), "chunk_id must be string"
        assert isinstance(chunk["text"], str), "text must be string"
        assert isinstance(chunk["url"], str), "url must be string"
        assert isinstance(chunk["chunk_index"], int), "chunk_index must be integer"
        assert isinstance(chunk["similarity_score"], (int, float)), "similarity_score must be numeric"

        # Additional validation based on contract requirements
        assert len(chunk["chunk_id"]) > 0, "chunk_id must not be empty"
        assert len(chunk["text"]) > 0, "text must not be empty"
        assert len(chunk["url"]) > 0, "url must not be empty"


if __name__ == "__main__":
    # Run tests if executed directly
    pytest.main([__file__])