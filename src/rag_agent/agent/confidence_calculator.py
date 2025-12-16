"""
Confidence Calculator for RAG Agent Responses

This module implements the confidence calculation logic for RAG agent responses,
evaluating how reliable the generated answers are based on various factors.
"""
import logging
from typing import List, Dict, Any
import numpy as np
from src.rag_agent.api.models.response_models import Source


logger = logging.getLogger('rag_agent.agent')


class ConfidenceCalculator:
    """
    Calculator for determining confidence scores of RAG agent responses
    """

    def __init__(self,
                 relevance_weight: float = 0.5,
                 answer_completeness_weight: float = 0.3,
                 source_diversity_weight: float = 0.2,
                 relevance_threshold: float = 0.5,
                 min_sources_for_confidence: int = 2):
        """
        Initialize the confidence calculator

        Args:
            relevance_weight: Weight for relevance-based confidence calculation
            answer_completeness_weight: Weight for answer completeness confidence
            source_diversity_weight: Weight for source diversity confidence
            relevance_threshold: Minimum similarity score to consider a source relevant
            min_sources_for_confidence: Minimum number of sources needed for high confidence
        """
        self.relevance_weight = relevance_weight
        self.answer_completeness_weight = answer_completeness_weight
        self.source_diversity_weight = source_diversity_weight
        self.relevance_threshold = relevance_threshold
        self.min_sources_for_confidence = min_sources_for_confidence

        logger.info("Confidence calculator initialized")

    def calculate_confidence(self,
                           answer: str,
                           sources: List[Source],
                           retrieved_chunks: List[Dict[str, Any]] = None) -> float:
        """
        Calculate confidence score for an answer based on multiple factors

        Args:
            answer: The generated answer
            sources: List of sources used to generate the answer
            retrieved_chunks: Optional list of retrieved chunks with additional metadata

        Returns:
            Confidence score between 0 and 1
        """
        # If there are no sources, return low confidence
        if not sources:
            return 0.1

        # If the answer indicates inability to answer, return low confidence
        if self._is_unanswerable_response(answer):
            return 0.1

        # Calculate individual confidence factors
        relevance_score = self._calculate_relevance_score(sources, retrieved_chunks)
        answer_completeness_score = self._calculate_answer_completeness_score(answer)
        source_diversity_score = self._calculate_source_diversity_score(sources)

        # Weighted combination of factors
        confidence = (
            self.relevance_weight * relevance_score +
            self.answer_completeness_weight * answer_completeness_score +
            self.source_diversity_weight * source_diversity_score
        )

        # Ensure confidence is between 0 and 1
        return min(max(confidence, 0.0), 1.0)

    def _is_unanswerable_response(self, answer: str) -> bool:
        """
        Check if the answer indicates the question is unanswerable

        Args:
            answer: The generated answer

        Returns:
            True if the answer indicates unanswerability, False otherwise
        """
        unanswerable_indicators = [
            "cannot answer",
            "not mentioned",
            "not provided",
            "not found",
            "no information",
            "insufficient information",
            "not specified"
        ]

        answer_lower = answer.lower()
        for indicator in unanswerable_indicators:
            if indicator in answer_lower:
                return True

        return False

    def _calculate_relevance_score(self,
                                 sources: List[Source],
                                 retrieved_chunks: List[Dict[str, Any]] = None) -> float:
        """
        Calculate relevance-based confidence score

        Args:
            sources: List of sources used to generate the answer
            retrieved_chunks: Optional list of retrieved chunks with additional metadata

        Returns:
            Relevance score between 0 and 1
        """
        if not sources:
            return 0.0

        # Calculate average similarity score of sources
        similarity_scores = [source.similarity_score for source in sources]
        avg_similarity = sum(similarity_scores) / len(similarity_scores)

        # Count how many sources have similarity above threshold
        relevant_sources_count = sum(1 for score in similarity_scores if score >= self.relevance_threshold)
        relevance_ratio = relevant_sources_count / len(similarity_scores)

        # Combine average similarity and ratio of relevant sources
        relevance_score = (avg_similarity * 0.7) + (relevance_ratio * 0.3)

        return min(relevance_score, 1.0)

    def _calculate_answer_completeness_score(self, answer: str) -> float:
        """
        Calculate answer completeness confidence score

        Args:
            answer: The generated answer

        Returns:
            Completeness score between 0 and 1
        """
        # Very basic heuristic based on answer length and structure
        if not answer:
            return 0.0

        # Normalize length score (arbitrary max of 1000 characters for normalization)
        length_score = min(len(answer) / 100.0, 1.0)  # Normalize to 0-1 scale

        # Check for basic answer structure (contains multiple sentences)
        sentences = [s.strip() for s in answer.split('.') if s.strip()]
        structure_score = min(len(sentences) / 3.0, 1.0)  # Normalize to 0-1 scale

        # Weighted combination
        completeness_score = (length_score * 0.6) + (structure_score * 0.4)

        return min(completeness_score, 1.0)

    def _calculate_source_diversity_score(self, sources: List[Source]) -> float:
        """
        Calculate source diversity confidence score

        Args:
            sources: List of sources used to generate the answer

        Returns:
            Diversity score between 0 and 1
        """
        if not sources:
            return 0.0

        # If we have fewer sources than minimum required, reduce confidence
        if len(sources) < self.min_sources_for_confidence:
            return len(sources) / self.min_sources_for_confidence

        # Calculate diversity based on similarity score variance
        similarity_scores = [source.similarity_score for source in sources]
        if len(similarity_scores) == 1:
            return 0.5  # Neutral score for single source

        # Calculate variance of similarity scores (higher variance indicates diverse sources)
        variance = np.var(similarity_scores)
        diversity_score = min(variance * 10, 1.0)  # Normalize variance to 0-1 scale

        # Also consider number of sources (more sources generally better)
        source_count_score = min(len(sources) / 10.0, 1.0)  # Normalize to 0-1 scale

        # Weighted combination
        final_diversity_score = (diversity_score * 0.7) + (source_count_score * 0.3)

        return min(final_diversity_score, 1.0)

    def get_confidence_explanation(self,
                                 answer: str,
                                 sources: List[Source],
                                 retrieved_chunks: List[Dict[str, Any]] = None) -> Dict[str, float]:
        """
        Get detailed breakdown of confidence calculation

        Args:
            answer: The generated answer
            sources: List of sources used to generate the answer
            retrieved_chunks: Optional list of retrieved chunks with additional metadata

        Returns:
            Dictionary with confidence breakdown
        """
        if not sources:
            return {
                'overall_confidence': 0.1,
                'relevance_score': 0.0,
                'answer_completeness_score': 0.0,
                'source_diversity_score': 0.0,
                'explanation': 'No sources provided for the answer'
            }

        if self._is_unanswerable_response(answer):
            return {
                'overall_confidence': 0.1,
                'relevance_score': 0.0,
                'answer_completeness_score': 0.0,
                'source_diversity_score': 0.0,
                'explanation': 'Answer indicates the question is unanswerable'
            }

        relevance_score = self._calculate_relevance_score(sources, retrieved_chunks)
        answer_completeness_score = self._calculate_answer_completeness_score(answer)
        source_diversity_score = self._calculate_source_diversity_score(sources)

        confidence = (
            self.relevance_weight * relevance_score +
            self.answer_completeness_weight * answer_completeness_score +
            self.source_diversity_weight * source_diversity_score
        )

        return {
            'overall_confidence': min(max(confidence, 0.0), 1.0),
            'relevance_score': relevance_score,
            'answer_completeness_score': answer_completeness_score,
            'source_diversity_score': source_diversity_score,
            'explanation': 'Confidence calculated based on relevance, completeness, and diversity of sources'
        }