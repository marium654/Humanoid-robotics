"""
Qdrant Client Wrapper for RAG Pipeline Validation

This module provides a wrapper around the Qdrant client to handle
vector store operations for the RAG pipeline validation system.
"""
import os
from typing import List, Dict, Any, Optional
from qdrant_client import QdrantClient
from qdrant_client.http import models
from qdrant_client.http.models import PointStruct
import logging
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from .error_logger import error_logger, ErrorType

logger = logging.getLogger(__name__)


class QdrantClientWrapper:
    """
    A wrapper class for Qdrant client operations specific to RAG validation
    """

    def __init__(self, url: Optional[str] = None, api_key: Optional[str] = None, collection_name: Optional[str] = None):
        """
        Initialize the Qdrant client wrapper

        Args:
            url: Qdrant server URL (defaults to environment variable)
            api_key: Qdrant API key (defaults to environment variable)
            collection_name: Name of the collection to use (defaults to environment variable)
        """
        self.url = url or os.getenv("QDRANT_URL")
        self.api_key = api_key or os.getenv("QDRANT_API_KEY")
        self.collection_name = collection_name or os.getenv("COLLECTION_NAME")

        if not self.url:
            raise ValueError("Qdrant URL must be provided either as parameter or in environment variables")
        if not self.collection_name:
            raise ValueError("Collection name must be provided either as parameter or in environment variables")

        # Initialize Qdrant client
        if self.api_key:
            self.client = QdrantClient(url=self.url, api_key=self.api_key)
        else:
            self.client = QdrantClient(url=self.url)

    def search(self, query_vector: List[float], top_k: int = 5, metadata_filter: Optional[Dict] = None) -> List[Dict[str, Any]]:
        """
        Perform a similarity search in the Qdrant collection

        Args:
            query_vector: The vector to search for (embedding)
            top_k: Number of top results to return
            metadata_filter: Optional filter for metadata fields

        Returns:
            List of matching points with payload and score
        """
        try:
            # Prepare the filter if provided
            search_filter = None
            if metadata_filter:
                conditions = []
                for key, value in metadata_filter.items():
                    conditions.append(
                        models.FieldCondition(
                            key=key,
                            match=models.MatchValue(value=value)
                        )
                    )

                if conditions:
                    search_filter = models.Filter(
                        must=conditions
                    )

            # Perform the search
            results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_vector,
                limit=top_k,
                query_filter=search_filter,
                with_payload=True,
                with_vectors=False
            )

            # Format results
            formatted_results = []
            for result in results:
                formatted_result = {
                    'id': result.id,
                    'score': result.score,
                    'payload': result.payload
                }
                formatted_results.append(formatted_result)

            return formatted_results

        except Exception as e:
            logger.error(f"Error performing search in Qdrant: {str(e)}")
            error_logger.log_connection_error("Qdrant", f"Search operation failed: {str(e)}")
            raise

    def get_point(self, point_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve a specific point by ID from the collection

        Args:
            point_id: The ID of the point to retrieve

        Returns:
            The point data or None if not found
        """
        try:
            points = self.client.retrieve(
                collection_name=self.collection_name,
                ids=[point_id],
                with_payload=True,
                with_vectors=False
            )

            if points:
                point = points[0]
                return {
                    'id': point.id,
                    'payload': point.payload
                }
            return None

        except Exception as e:
            logger.error(f"Error retrieving point {point_id} from Qdrant: {str(e)}")
            error_logger.log_missing_vector_error(
                query_id="unknown",
                vector_id=point_id,
                description=f"Failed to retrieve point: {str(e)}"
            )
            raise

    def get_collection_info(self) -> Dict[str, Any]:
        """
        Get information about the collection

        Returns:
            Collection information including vector size, number of points, etc.
        """
        try:
            collection_info = self.client.get_collection(collection_name=self.collection_name)
            return {
                'name': collection_info.config.params.vectors_config.size,
                'vector_size': collection_info.config.params.vectors_config.size,
                'count': collection_info.points_count,
                'config': collection_info.config.dict()
            }
        except Exception as e:
            logger.error(f"Error getting collection info: {str(e)}")
            error_logger.log_connection_error("Qdrant", f"Failed to get collection info: {str(e)}")
            raise

    def validate_connection(self) -> bool:
        """
        Validate that we can connect to Qdrant and access the collection

        Returns:
            True if connection is successful, False otherwise
        """
        try:
            # Try to get collection info to verify connection
            self.get_collection_info()
            return True
        except Exception as e:
            logger.error(f"Failed to validate Qdrant connection: {str(e)}")
            error_logger.log_connection_error("Qdrant", f"Connection validation failed: {str(e)}")
            return False