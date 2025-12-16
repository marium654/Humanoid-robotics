"""
Health Endpoint for RAG Agent Backend

This module implements the /health endpoint for the RAG agent backend API.
The endpoint provides system health information and connectivity status
for external services.
"""
import logging
import os
import time
from typing import Optional
from fastapi import APIRouter, HTTPException
from datetime import datetime

from src.rag_agent.api.health_service import HealthService
from src.rag_agent.retrieval.qdrant_client_wrapper import QdrantClientWrapper
from src.rag_agent.retrieval.embedding_generator import EmbeddingGenerator
from src.rag_agent.api.models.response_models import HealthResponse
from src.rag_agent.api.models.request_models import HealthRequest


# Initialize router
router = APIRouter()
logger = logging.getLogger('rag_agent.api')

# Global health service instance
health_service: Optional[HealthService] = None


def initialize_health_service():
    """Initialize the health service with required dependencies"""
    global health_service

    # Get API keys from environment
    openai_api_key = os.getenv("OPENAI_API_KEY")
    qdrant_url = os.getenv("QDRANT_URL", "http://localhost:6333")
    qdrant_api_key = os.getenv("QDRANT_API_KEY")
    cohere_api_key = os.getenv("COHERE_API_KEY")

    if not openai_api_key:
        raise ValueError("OPENAI_API_KEY environment variable is required")
    if not cohere_api_key:
        raise ValueError("COHERE_API_KEY environment variable is required")

    # Initialize dependencies
    qdrant_client = QdrantClientWrapper(
        host=qdrant_url,
        api_key=qdrant_api_key
    )

    embedding_generator = EmbeddingGenerator(
        api_key=cohere_api_key
    )

    # Initialize health service
    health_service = HealthService(
        qdrant_client=qdrant_client,
        embedding_generator=embedding_generator,
        openai_api_key=openai_api_key
    )

    logger.info("Health service initialized successfully")


@router.on_event("startup")
async def startup_event():
    """Initialize the health service when the application starts"""
    try:
        initialize_health_service()
        logger.info("Health service startup completed")
    except Exception as e:
        logger.error(f"Failed to initialize health service: {str(e)}")
        raise


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Perform a health check on the RAG agent system

    Returns:
        HealthResponse with overall system status and dependency information
    """
    start_time = time.time()
    logger.info("Health check requested")

    try:
        # Ensure health service is initialized
        if health_service is None:
            raise HTTPException(status_code=500, detail="Health service not initialized")

        # Perform the health check
        health_result = health_service.check_overall_health()

        # Calculate total processing time
        total_processing_time = (time.time() - start_time) * 1000  # Convert to milliseconds

        # Update response time in the result
        health_result['response_time_ms'] = total_processing_time

        logger.info(f"Health check completed in {total_processing_time:.2f}ms with status: {health_result['status']}")

        # Create HealthResponse object
        response = HealthResponse(
            status=health_result['status'],
            timestamp=datetime.fromisoformat(health_result['timestamp']),
            dependencies=health_result['dependencies'],
            response_time_ms=health_result['response_time_ms']
        )

        return response

    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Error during health check: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error during health check: {str(e)}")


@router.post("/health", response_model=HealthResponse)
async def health_check_post(request: HealthRequest):
    """
    Alternative POST endpoint for health check (for cases where GET is not suitable)

    Args:
        request: Health check request (currently empty as it's a GET-like operation)

    Returns:
        HealthResponse with overall system status and dependency information
    """
    return await health_check()