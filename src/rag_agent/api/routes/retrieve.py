"""
Retrieve Endpoint for RAG Agent Backend

This module implements the /retrieve endpoint for the RAG agent backend API.
The endpoint allows direct access to the vector store retrieval functionality.
"""
import logging
import os
import time
from typing import Optional
from fastapi import APIRouter, HTTPException
from datetime import datetime
import uuid

from src.rag_agent.retrieval.qdrant_client_wrapper import QdrantClientWrapper
from src.rag_agent.retrieval.embedding_generator import EmbeddingGenerator
from src.rag_agent.api.models.request_models import RetrieveRequest
from src.rag_agent.api.models.response_models import RetrieveResponse, Chunk
from src.rag_agent.retrieval.result_processor import ResultProcessor


# Initialize router
router = APIRouter()
logger = logging.getLogger('rag_agent.api')

# Global components for retrieval
qdrant_client: Optional[QdrantClientWrapper] = None
embedding_generator: Optional[EmbeddingGenerator] = None
result_processor: Optional[ResultProcessor] = None


def initialize_retrieve_components():
    """Initialize the components needed for retrieval"""
    global qdrant_client, embedding_generator, result_processor

    # Get API keys from environment
    qdrant_url = os.getenv("QDRANT_URL", "http://localhost:6333")
    qdrant_api_key = os.getenv("QDRANT_API_KEY")
    cohere_api_key = os.getenv("COHERE_API_KEY")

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

    result_processor = ResultProcessor()

    logger.info("Retrieve components initialized successfully")


@router.on_event("startup")
async def startup_event():
    """Initialize the retrieve components when the application starts"""
    try:
        initialize_retrieve_components()
        logger.info("Retrieve components startup completed")
    except Exception as e:
        logger.error(f"Failed to initialize retrieve components: {str(e)}")
        raise


@router.post("/retrieve", response_model=RetrieveResponse)
async def retrieve_chunks(request: RetrieveRequest):
    """
    Retrieve relevant chunks from the vector store based on the query

    Args:
        request: Retrieve request with query and parameters

    Returns:
        RetrieveResponse with retrieved chunks and metadata
    """
    start_time = time.time()
    logger.info(f"Retrieve request received: {request.query[:50]}...")

    try:
        # Validate inputs
        if not request.query or not request.query.strip():
            raise HTTPException(status_code=400, detail="Query cannot be empty")

        if len(request.query.strip()) < 3:
            raise HTTPException(status_code=400, detail="Query must be at least 3 characters long")

        # Ensure components are initialized
        if qdrant_client is None or embedding_generator is None:
            raise HTTPException(status_code=500, detail="Retrieve components not initialized")

        # Generate embedding for the query
        query_embedding = embedding_generator.generate_single(request.query)

        # Search in Qdrant
        results = qdrant_client.search(
            query_vector=query_embedding,
            top_k=request.top_k
        )

        # Create Chunk objects from results
        raw_chunks = []
        for point in results:
            payload = point.payload
            chunk = Chunk(
                chunk_id=point.id,
                text=payload.get('text', ''),
                url=payload.get('url', ''),
                chunk_index=payload.get('chunk_index', 0),
                similarity_score=point.score
            )
            raw_chunks.append(chunk)

        # Process results using the result processor
        processed_results = result_processor.process_results(
            raw_chunks,
            min_similarity_score=request.min_similarity_score
        )

        retrieval_time = (time.time() - start_time) * 1000  # Convert to milliseconds

        # Create response
        response = RetrieveResponse(
            query_id=str(uuid.uuid4()),
            retrieved_chunks=processed_results,
            retrieval_time_ms=retrieval_time,
            total_chunks_found=len(processed_results),
            timestamp=datetime.now()
        )

        logger.info(f"Retrieved {len(processed_results)} chunks in {retrieval_time:.2f}ms")

        return response

    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Error during retrieval: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error during retrieval: {str(e)}")