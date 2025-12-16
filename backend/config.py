"""
Configuration module for RAG Chatbot API
Handles environment variables and application settings
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # Cohere API Configuration
    cohere_api_key: str = os.getenv("COHERE_API_KEY", "")

    # Qdrant Configuration
    qdrant_url: str = os.getenv("QDRANT_URL", "")
    qdrant_api_key: str = os.getenv("QDRANT_API_KEY", "")

    # Docusaurus Site Configuration
    site_url: str = os.getenv("SITE_URL", "https://vercel.com/marium-anwars-projects/humanoid-robotics")

    # Application Configuration
    app_title: str = "RAG Chatbot API"
    app_description: str = "API for RAG-based question answering from book content"
    app_version: str = "1.0.0"

    # Processing Configuration
    max_tokens_per_chunk: int = 1500
    chunk_overlap: int = 200
    max_crawl_pages: int = 100

    # Search Configuration
    default_top_k: int = 5
    default_min_score: float = 0.5

    class Config:
        env_file = ".env"
        case_sensitive = False


# Create a global settings instance
settings = Settings()


def validate_config():
    """Validate that required configuration values are present"""
    errors = []

    if not settings.cohere_api_key:
        errors.append("COHERE_API_KEY environment variable is required")

    if not settings.qdrant_url:
        errors.append("QDRANT_URL environment variable is required")

    if not settings.qdrant_api_key:
        errors.append("QDRANT_API_KEY environment variable is required")

    if errors:
        raise ValueError("Configuration validation failed:\n" + "\n".join(errors))

    return True