"""
Health Service for RAG Agent Backend

This module implements health checking functionality for the RAG agent system,
including connectivity checks for external services like OpenAI, Qdrant, and Cohere.
"""
import logging
import time
import asyncio
from typing import Dict, Any, Optional
from datetime import datetime

from src.rag_agent.retrieval.qdrant_client_wrapper import QdrantClientWrapper
from src.rag_agent.retrieval.embedding_generator import EmbeddingGenerator
from openai import OpenAI


logger = logging.getLogger('rag_agent.api')


class HealthService:
    """
    Service class to handle health checks for the RAG agent system
    """

    def __init__(self,
                 qdrant_client: QdrantClientWrapper,
                 embedding_generator: EmbeddingGenerator,
                 openai_api_key: str):
        """
        Initialize the health service

        Args:
            qdrant_client: Qdrant client wrapper for connectivity checks
            embedding_generator: Embedding generator for connectivity checks
            openai_api_key: OpenAI API key for connectivity checks
        """
        self.qdrant_client = qdrant_client
        self.embedding_generator = embedding_generator
        self.openai_client = OpenAI(api_key=openai_api_key)

        logger.info("Health service initialized")

    def check_overall_health(self) -> Dict[str, Any]:
        """
        Perform overall health check for the system

        Returns:
            Dictionary with overall health status and individual component statuses
        """
        start_time = time.time()

        # Check individual components
        qdrant_status = self.check_qdrant_health()
        openai_status = self.check_openai_health()
        cohere_status = self.check_cohere_health()

        # Determine overall status based on component statuses
        all_healthy = all([
            qdrant_status['status'] == 'connected',
            openai_status['status'] == 'connected',
            cohere_status['status'] == 'connected'
        ])

        overall_status = 'healthy' if all_healthy else 'degraded'

        total_response_time = (time.time() - start_time) * 1000  # Convert to milliseconds

        return {
            'status': overall_status,
            'timestamp': datetime.now().isoformat(),
            'dependencies': {
                'qdrant': qdrant_status,
                'openai': openai_status,
                'cohere': cohere_status
            },
            'response_time_ms': total_response_time
        }

    def check_qdrant_health(self) -> Dict[str, Any]:
        """
        Check health of Qdrant connection

        Returns:
            Dictionary with Qdrant health status and response time
        """
        start_time = time.time()

        try:
            is_connected = self.qdrant_client.validate_connection()
            response_time = (time.time() - start_time) * 1000

            if is_connected:
                return {
                    'status': 'connected',
                    'response_time_ms': response_time
                }
            else:
                return {
                    'status': 'disconnected',
                    'response_time_ms': response_time,
                    'error': 'Failed to validate connection to Qdrant'
                }
        except Exception as e:
            response_time = (time.time() - start_time) * 1000
            logger.error(f"Qdrant health check failed: {str(e)}")
            return {
                'status': 'error',
                'response_time_ms': response_time,
                'error': str(e)
            }

    def check_openai_health(self) -> Dict[str, Any]:
        """
        Check health of OpenAI connection

        Returns:
            Dictionary with OpenAI health status and response time
        """
        start_time = time.time()

        try:
            # Make a simple API call to test connectivity
            response = self.openai_client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": "Hello"}],
                max_tokens=5,
                timeout=10  # 10 second timeout
            )

            response_time = (time.time() - start_time) * 1000

            if response:
                return {
                    'status': 'connected',
                    'response_time_ms': response_time
                }
            else:
                return {
                    'status': 'disconnected',
                    'response_time_ms': response_time,
                    'error': 'OpenAI API returned no response'
                }
        except Exception as e:
            response_time = (time.time() - start_time) * 1000
            logger.error(f"OpenAI health check failed: {str(e)}")
            return {
                'status': 'error',
                'response_time_ms': response_time,
                'error': str(e)
            }

    def check_cohere_health(self) -> Dict[str, Any]:
        """
        Check health of Cohere connection

        Returns:
            Dictionary with Cohere health status and response time
        """
        start_time = time.time()

        try:
            # Generate a simple embedding to test connectivity
            test_embedding = self.embedding_generator.generate_single("health check")
            response_time = (time.time() - start_time) * 1000

            if test_embedding and len(test_embedding) > 0:
                return {
                    'status': 'connected',
                    'response_time_ms': response_time
                }
            else:
                return {
                    'status': 'disconnected',
                    'response_time_ms': response_time,
                    'error': 'Cohere API returned empty embedding'
                }
        except Exception as e:
            response_time = (time.time() - start_time) * 1000
            logger.error(f"Cohere health check failed: {str(e)}")
            return {
                'status': 'error',
                'response_time_ms': response_time,
                'error': str(e)
            }