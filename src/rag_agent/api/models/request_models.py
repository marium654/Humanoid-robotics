"""
Request Models for RAG Agent Backend API

This module defines the request models for the RAG agent backend API
based on the API contract specification.
"""
from pydantic import BaseModel, Field
from typing import Optional, List


class QuestionRequest(BaseModel):
    """
    Request model for the /ask endpoint
    """
    question: str = Field(..., description="The user's question text", min_length=1, max_length=10000)
    max_tokens: Optional[int] = Field(500, ge=1, le=4000, description="Maximum number of tokens in the response")
    temperature: Optional[float] = Field(0.7, ge=0.0, le=2.0, description="Sampling temperature for the agent")


class RetrieveRequest(BaseModel):
    """
    Request model for the /retrieve endpoint
    """
    query: str = Field(..., description="The query text to search for", min_length=1, max_length=10000)
    top_k: Optional[int] = Field(5, ge=1, le=20, description="Number of top results to retrieve")
    min_similarity_score: Optional[float] = Field(0.5, ge=0.0, le=1.0, description="Minimum similarity threshold")


class HealthRequest(BaseModel):
    """
    Request model for the /health endpoint (empty as it's a GET request)
    """
    pass