"""
Embedding Generator for RAG Agent Backend

This module generates embeddings for text using the Cohere API.
"""
import os
import logging
from typing import List
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)


class EmbeddingGenerator:
    """
    A class to generate embeddings for text using Cohere API
    """

    def __init__(self):
        """
        Initialize the embedding generator
        """
        # Import here to avoid dependency issues if cohere is not available
        try:
            import cohere
        except ImportError:
            raise ImportError("Cohere library is required for embedding generation. Install with 'pip install cohere'")

        # Get API key from environment
        api_key = os.getenv("COHERE_API_KEY")
        if not api_key:
            raise ValueError("COHERE_API_KEY environment variable is required for embedding generation")

        # Initialize Cohere client
        self.co = cohere.Client(api_key)
        self.logger = logger

    def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for the given text using Cohere API

        Args:
            text: The text to generate embedding for

        Returns:
            List of float representing the embedding vector
        """
        try:
            # Generate embedding
            response = self.co.embed(
                texts=[text],
                model="embed-english-v3.0",  # Using a common Cohere embedding model
                input_type="search_query"  # Specify the input type for better embeddings
            )

            # Extract embedding from response
            embedding = response.embeddings[0]  # Get the first (and only) embedding
            return embedding

        except Exception as e:
            self.logger.error(f"Error generating embedding for text '{text[:50]}...': {str(e)}")
            raise

    def generate_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for a batch of texts using Cohere API

        Args:
            texts: List of texts to generate embeddings for

        Returns:
            List of embedding vectors
        """
        try:
            # Generate embeddings
            response = self.co.embed(
                texts=texts,
                model="embed-english-v3.0",
                input_type="search_query"
            )

            # Extract embeddings from response
            embeddings = response.embeddings
            return embeddings

        except Exception as e:
            self.logger.error(f"Error generating embeddings for batch of {len(texts)} texts: {str(e)}")
            raise