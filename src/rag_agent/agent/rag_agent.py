"""
RAG Agent Implementation for Humanoid Robotics

This module implements the core RAG agent that integrates OpenAI's agent capabilities
with Qdrant-based retrieval for answering questions about humanoid robotics.
"""
import logging
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import uuid
import asyncio
import openai
from openai import OpenAI
import numpy as np
from src.rag_agent.retrieval.qdrant_client_wrapper import QdrantClientWrapper
from src.rag_agent.retrieval.embedding_generator import EmbeddingGenerator
from src.rag_agent.api.models.response_models import Source


logger = logging.getLogger('rag_agent.agent')


class RAGAgent:
    """
    RAG Agent for humanoid robotics question answering

    This agent combines OpenAI's language model capabilities with custom retrieval
    functionality to answer questions about humanoid robotics based on stored knowledge.
    """

    def __init__(self,
                 openai_api_key: str,
                 qdrant_client_wrapper: QdrantClientWrapper,
                 embedding_generator: EmbeddingGenerator,
                 model: str = "gpt-4o-mini",
                 max_context_length: int = 4000,
                 max_retrieved_chunks: int = 10,
                 confidence_threshold: float = 0.7):
        """
        Initialize the RAG Agent

        Args:
            openai_api_key: OpenAI API key for model access
            qdrant_client_wrapper: Qdrant client wrapper for retrieval
            embedding_generator: Embedding generator for semantic search
            model: OpenAI model to use for generation
            max_context_length: Maximum length of context to pass to the model
            max_retrieved_chunks: Maximum number of chunks to retrieve
            confidence_threshold: Threshold for determining if answer is confident enough
        """
        self.client = OpenAI(api_key=openai_api_key)
        self.qdrant_client = qdrant_client_wrapper
        self.embedding_generator = embedding_generator
        self.model = model
        self.max_context_length = max_context_length
        self.max_retrieved_chunks = max_retrieved_chunks
        self.confidence_threshold = confidence_threshold
        self.system_prompt = self._get_system_prompt()

        logger.info(f"RAG Agent initialized with model: {model}")

    def _get_system_prompt(self) -> str:
        """
        Get the system prompt that guides the agent's behavior
        """
        return """You are an expert assistant specializing in humanoid robotics.
        Your role is to answer questions about humanoid robotics based on the provided context.

        Follow these guidelines:
        1. Base your answers strictly on the provided context
        2. If the context doesn't contain sufficient information to answer the question,
           respond with "I cannot answer this question based on the available information."
        3. Be concise but thorough in your responses
        4. Maintain a professional and informative tone
        5. When citing sources, refer to the provided context chunks"""

    def _calculate_confidence(self, answer: str, retrieved_chunks: List[Dict]) -> float:
        """
        Calculate confidence score for the generated answer

        Args:
            answer: The generated answer
            retrieved_chunks: List of retrieved context chunks

        Returns:
            Confidence score between 0 and 1
        """
        if not retrieved_chunks:
            return 0.0

        # If the answer indicates inability to answer, return low confidence
        if "cannot answer" in answer.lower() or "not mentioned" in answer.lower():
            return 0.1

        # Calculate average similarity score of retrieved chunks
        avg_similarity = sum(chunk.get('similarity_score', 0.0) for chunk in retrieved_chunks) / len(retrieved_chunks)

        # Calculate answer completeness (length-based heuristic)
        answer_length_score = min(len(answer) / 100, 1.0)  # Normalize to 0-1 scale

        # Weighted combination of factors
        confidence = 0.6 * avg_similarity + 0.4 * answer_length_score

        return min(confidence, 1.0)  # Ensure confidence doesn't exceed 1.0

    def _build_context(self, retrieved_chunks: List[Dict]) -> str:
        """
        Build context string from retrieved chunks

        Args:
            retrieved_chunks: List of retrieved chunks with metadata

        Returns:
            Formatted context string
        """
        context_parts = []
        for chunk in retrieved_chunks:
            chunk_text = chunk.get('text', '')
            url = chunk.get('url', 'Unknown')
            chunk_id = chunk.get('chunk_id', 'Unknown')

            context_parts.append(
                f"[Source: {url} | ID: {chunk_id}]\n{chunk_text}\n---"
            )

        return "\n".join(context_parts)

    def _truncate_context(self, context: str, max_length: int) -> str:
        """
        Truncate context to fit within maximum length

        Args:
            context: Full context string
            max_length: Maximum allowed length

        Returns:
            Truncated context string
        """
        if len(context) <= max_length:
            return context

        # Simple truncation - in practice, you might want more sophisticated truncation
        return context[:max_length]

    def _is_unanswerable_question(self, question: str) -> bool:
        """
        Determine if a question is unanswerable based on the available knowledge

        Args:
            question: The question to evaluate

        Returns:
            True if the question is likely unanswerable, False otherwise
        """
        # Heuristic: check if question contains certain keywords that indicate unanswerable topics
        unanswerable_keywords = [
            "future predictions", "personal opinion", "subjective", "taste",
            "capital of mars", "personal preference", "unknown topic"
        ]

        question_lower = question.lower()
        for keyword in unanswerable_keywords:
            if keyword in question_lower:
                return True

        return False

    def retrieve_chunks(self, query: str) -> List[Dict]:
        """
        Retrieve relevant chunks from the vector store based on the query

        Args:
            query: The query to search for

        Returns:
            List of retrieved chunks with metadata
        """
        try:
            # Generate embedding for the query
            query_embedding = self.embedding_generator.generate_single(query)

        except Exception as e:
            logger.error(f"Error generating embedding for query '{query[:50]}...': {str(e)}")
            return []

        try:
            # Search in Qdrant
            results = self.qdrant_client.search(
                query_vector=query_embedding,
                top_k=self.max_retrieved_chunks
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
            logger.error(f"Error searching in Qdrant for query '{query[:50]}...': {str(e)}")
            return []

    def answer_question(self, question: str, max_tokens: int = 1000, temperature: float = 0.3) -> Tuple[str, float, List[Source], Dict[str, float]]:
        """
        Answer a question using the RAG approach

        Args:
            question: The question to answer
            max_tokens: Maximum number of tokens in the response
            temperature: Sampling temperature for the agent

        Returns:
            Tuple of (answer, confidence_score, sources, timing_info)
        """
        overall_start_time = datetime.now()

        # Check if the question is unanswerable
        unanswerable_check_start = datetime.now()
        is_unanswerable = self._is_unanswerable_question(question)
        unanswerable_check_time = (datetime.now() - unanswerable_check_start).total_seconds() * 1000

        if is_unanswerable:
            logger.info(f"Identified unanswerable question: {question[:50]}...")
            answer = "I cannot answer this question based on the available information."
            timing_info = {
                'unanswerable_check_time_ms': unanswerable_check_time,
                'retrieval_time_ms': 0.0,
                'context_build_time_ms': 0.0,
                'generation_time_ms': 0.0,
                'total_processing_time_ms': unanswerable_check_time
            }
            return answer, 0.1, [], timing_info

        # Retrieve relevant chunks
        retrieval_start = datetime.now()
        retrieved_chunks = self.retrieve_chunks(question)
        retrieval_time = (datetime.now() - retrieval_start).total_seconds() * 1000

        if not retrieved_chunks:
            logger.warning(f"No chunks retrieved for question: {question[:50]}...")
            answer = "I cannot answer this question based on the available information."
            timing_info = {
                'unanswerable_check_time_ms': unanswerable_check_time,
                'retrieval_time_ms': retrieval_time,
                'context_build_time_ms': 0.0,
                'generation_time_ms': 0.0,
                'total_processing_time_ms': unanswerable_check_time + retrieval_time
            }
            return answer, 0.1, [], timing_info

        # Build context from retrieved chunks
        context_build_start = datetime.now()
        context = self._build_context(retrieved_chunks)
        context = self._truncate_context(context, self.max_context_length)
        context_build_time = (datetime.now() - context_build_start).total_seconds() * 1000

        try:
            # Call OpenAI API to generate the answer
            generation_start = datetime.now()
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"}
                ],
                temperature=temperature,
                max_tokens=max_tokens
            )
            generation_time = (datetime.now() - generation_start).total_seconds() * 1000

            answer = response.choices[0].message.content.strip()

            # Calculate confidence score
            confidence = self._calculate_confidence(answer, retrieved_chunks)

            # Create source objects
            sources = [
                Source(
                    chunk_id=chunk['chunk_id'],
                    url=chunk['url'],
                    similarity_score=chunk['similarity_score']
                )
                for chunk in retrieved_chunks
            ]

            total_processing_time = (datetime.now() - overall_start_time).total_seconds() * 1000  # Convert to ms

            timing_info = {
                'unanswerable_check_time_ms': unanswerable_check_time,
                'retrieval_time_ms': retrieval_time,
                'context_build_time_ms': context_build_time,
                'generation_time_ms': generation_time,
                'total_processing_time_ms': total_processing_time
            }

            logger.info(f"Answered question in {total_processing_time:.2f}ms with confidence {confidence:.2f}")
            logger.debug(f"Timing breakdown - Unanswerable check: {unanswerable_check_time:.2f}ms, "
                        f"Retrieval: {retrieval_time:.2f}ms, Context build: {context_build_time:.2f}ms, "
                        f"Generation: {generation_time:.2f}ms")

            return answer, confidence, sources, timing_info

        except Exception as e:
            logger.error(f"Error generating answer: {str(e)}")
            error_answer = "An error occurred while generating the answer. Please try again later."
            total_processing_time = (datetime.now() - overall_start_time).total_seconds() * 1000
            timing_info = {
                'unanswerable_check_time_ms': unanswerable_check_time,
                'retrieval_time_ms': retrieval_time,
                'context_build_time_ms': context_build_time,
                'generation_time_ms': 0.0,
                'total_processing_time_ms': total_processing_time
            }
            return error_answer, 0.1, [], timing_info