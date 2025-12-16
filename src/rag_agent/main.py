"""
Main FastAPI Application for RAG Agent Backend

This module defines the main FastAPI application for the RAG agent backend system.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app instance
app = FastAPI(
    title="RAG Agent Backend API",
    description="API for RAG agent system with OpenAI integration and Qdrant retrieval",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import and include API routes
from .api.routes import ask, health, retrieve

# Include the routes
app.include_router(ask.router, prefix="/api/v1", tags=["ask"])
app.include_router(health.router, prefix="/api/v1", tags=["health"])
app.include_router(retrieve.router, prefix="/api/v1", tags=["retrieve"])

# Root endpoint
@app.get("/")
async def root():
    return {"message": "RAG Agent Backend API", "status": "running"}


logger.info("RAG Agent Backend API initialized successfully")