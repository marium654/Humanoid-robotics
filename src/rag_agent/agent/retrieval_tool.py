"""
Retrieval Tool for OpenAI Agent

This module implements a retrieval tool that can be used by the OpenAI agent
to search for relevant information from the Qdrant vector store.
"""
import logging
from typing import Dict, List, Any
from src.rag_agent.retrieval.qdrant_client_wrapper import QdrantClientWrapper
from src.rag_agent.retrieval.embedding_generator import EmbeddingGenerator


logger = logging.getLogger('rag_agent.agent')


class RetrievalTool:
    """
    A tool that allows the OpenAI agent to retrieve relevant information
    from the Qdrant vector store based on a query.
    """

    def __init__(self,
                 qdrant_client_wrapper: QdrantClientWrapper,
                 embedding_generator: EmbeddingGenerator,
                 max_chunks: int = 10):
        """
        Initialize the retrieval tool

        Args:
            qdrant_client_wrapper: Qdrant client wrapper for vector store operations
            embedding_generator: Embedding generator for semantic search
            max_chunks: Maximum number of chunks to retrieve
        """
        self.qdrant_client = qdrant_client_wrapper
        self.embedding_generator = embedding_generator
        self.max_chunks = max_chunks

        logger.info("Retrieval tool initialized")

    def get_name(self) -> str:
        """
        Get the name of the tool for OpenAI agent registration
        """
        return "retrieve_information"

    def get_description(self) -> str:
        """
        Get the description of the tool for OpenAI agent registration
        """
        return """Use this tool to retrieve relevant information from the humanoid robotics knowledge base.
        The input should be a search query as a string. The tool will return a list of relevant text chunks
        with their sources and similarity scores."""

    def get_parameters(self) -> Dict[str, Any]:
        """
        Get the parameters schema for the tool
        """
        return {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query to find relevant information"
                }
            },
            "required": ["query"]
        }

    def retrieve(self, query: str) -> List[Dict[str, Any]]:
        """
        Retrieve relevant chunks from the vector store based on the query

        Args:
            query: The search query

        Returns:
            List of retrieved chunks with metadata
        """
        try:
            # Generate embedding for the query
            query_embedding = self.embedding_generator.generate_single(query)

            # Search in Qdrant
            results = self.qdrant_client.search(
                query_vector=query_embedding,
                top_k=self.max_chunks
            )

            # Format results
            chunks = []
            for point in results:
                payload = point.payload
                chunk = {
                    'chunk_id': point.id,
                    'text': payload.get('text', ''),
                    'url': payload.get('url', ''),
                    'chunk_index': payload.get('chunk_index', 0),
                    'similarity_score': point.score
                }
                chunks.append(chunk)

            logger.info(f"Retrieved {len(chunks)} chunks for query: {query[:50]}...")
            return chunks

        except Exception as e:
            logger.error(f"Error retrieving chunks: {str(e)}")
            return []

    def format_chunks_for_agent(self, chunks: List[Dict[str, Any]]) -> str:
        """
        Format retrieved chunks for inclusion in the agent's context

        Args:
            chunks: List of retrieved chunks

        Returns:
            Formatted string with chunk information
        """
        if not chunks:
            return "No relevant information found in the knowledge base."

        formatted_chunks = []
        for chunk in chunks:
            chunk_text = chunk.get('text', '')
            url = chunk.get('url', 'Unknown')
            similarity_score = chunk.get('similarity_score', 0.0)

            formatted_chunk = f"""
[Source: {url}]
[Relevance: {similarity_score:.2f}]
Content: {chunk_text}
---
"""
            formatted_chunks.append(formatted_chunk)

        return "\n".join(formatted_chunks)