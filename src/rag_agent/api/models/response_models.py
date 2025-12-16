"""
Response Models for RAG Agent Backend API

This module defines the response models for the RAG agent backend API
based on the API contract specification.
"""
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class Source(BaseModel):
    """
    Source model representing a document chunk used in the answer
    """
    chunk_id: str = Field(..., description="Unique identifier of the source chunk")
    url: str = Field(..., description="URL of the source document")
    similarity_score: float = Field(..., ge=0.0, le=1.0, description="Similarity score between 0 and 1")


class Metadata(BaseModel):
    """
    Metadata model containing additional information about the response
    """
    retrieval_time_ms: float = Field(..., ge=0, description="Time taken for retrieval in milliseconds")
    agent_processing_time_ms: float = Field(..., ge=0, description="Time taken for agent processing in milliseconds")
    total_processing_time_ms: float = Field(..., ge=0, description="Total processing time in milliseconds")
    retrieved_chunks_count: int = Field(..., ge=0, description="Number of chunks retrieved")
    model_used: str = Field(..., description="Name of the model used for processing")


class AnswerResponse(BaseModel):
    """
    Response model for the /ask endpoint
    """
    answer_id: str = Field(..., description="Unique identifier for this answer")
    answer: str = Field(..., description="The agent's response to the question")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Confidence indicator between 0 and 1")
    sources: List[Source] = Field(..., description="List of sources used to generate the answer")
    metadata: Metadata = Field(..., description="Additional information about the response")
    timestamp: datetime = Field(..., description="ISO 8601 timestamp of the response")


class Chunk(BaseModel):
    """
    Chunk model representing a document chunk from retrieval
    """
    chunk_id: str = Field(..., description="Unique identifier of the chunk")
    text: str = Field(..., description="The text content of the chunk")
    url: str = Field(..., description="Source URL of the chunk")
    chunk_index: int = Field(..., description="Position of the chunk in the source document")
    similarity_score: float = Field(..., ge=0.0, le=1.0, description="Similarity score between 0 and 1")


class RetrieveResponse(BaseModel):
    """
    Response model for the /retrieve endpoint
    """
    query_id: str = Field(..., description="Unique identifier for this query")
    retrieved_chunks: List[Chunk] = Field(..., description="Retrieved document chunks")
    retrieval_time_ms: float = Field(..., ge=0, description="Time taken for retrieval in milliseconds")
    total_chunks_found: int = Field(..., ge=0, description="Total number of chunks found")
    timestamp: datetime = Field(..., description="ISO 8601 timestamp of the response")


class DependencyStatus(BaseModel):
    """
    Model for individual dependency status
    """
    status: str = Field(..., description="Status of the dependency (connected, disconnected, error)")
    response_time_ms: Optional[float] = Field(None, ge=0, description="Response time in milliseconds")


class HealthResponse(BaseModel):
    """
    Response model for the /health endpoint
    """
    status: str = Field(..., description="Overall system status (healthy, degraded, unavailable)")
    timestamp: datetime = Field(..., description="ISO 8601 timestamp of the check")
    dependencies: dict = Field(..., description="Status of each dependency")
    response_time_ms: float = Field(..., ge=0, description="Time taken for the health check")


class ErrorResponse(BaseModel):
    """
    Response model for error responses
    """
    error: str = Field(..., description="Error code")
    message: str = Field(..., description="Human-readable error message")
    details: Optional[str] = Field(None, description="Additional error details")