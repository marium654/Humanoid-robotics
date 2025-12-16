"""
Data Models for RAG Pipeline Validation

This module defines the data models used in the RAG retrieval validation system
based on the entities defined in the data-model.md specification.
"""
from typing import List, Dict, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class ErrorType(Enum):
    """Types of errors that can occur during validation"""
    MISSING_VECTOR = "missing_vector"
    MALFORMED_METADATA = "malformed_metadata"
    LOW_QUALITY_MATCH = "low_quality_match"
    CONNECTION_ERROR = "connection_error"
    INVALID_QUERY = "invalid_query"
    RETRIEVAL_FAILED = "retrieval_failed"


@dataclass
class Query:
    """
    A text input representing a user question or search request that needs to be matched against document chunks
    """
    id: str
    text: str
    expected_chunks: List[str] = field(default_factory=list)
    category: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)

    def validate(self) -> List[str]:
        """Validate the query and return a list of validation errors"""
        errors = []
        if not self.text.strip():
            errors.append("Text must not be empty")
        if self.id == "":
            errors.append("ID must be provided")
        return errors


@dataclass
class DocumentChunk:
    """
    A segment of text from the book that has been processed and stored in the vector database
    """
    chunk_id: str
    text_content: str
    url: str
    chunk_index: int
    embedding_vector: List[float] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def validate(self) -> List[str]:
        """Validate the document chunk and return a list of validation errors"""
        errors = []
        if not self.text_content.strip():
            errors.append("Text content must not be empty")
        if self.chunk_index < 0:
            errors.append("Chunk index must be a non-negative integer")
        if not self.url:
            errors.append("URL must be provided and valid")
        return errors


@dataclass
class RetrievalResult:
    """
    A ranked list of document chunks with associated metadata that match the input query
    """
    query_id: str
    retrieved_chunks: List[Dict[str, Any]] = field(default_factory=list)
    scores: List[float] = field(default_factory=list)
    retrieval_time_ms: float = 0.0
    timestamp: datetime = field(default_factory=datetime.now)
    accuracy_metrics: Optional[Dict[str, float]] = None

    def validate(self) -> List[str]:
        """Validate the retrieval result and return a list of validation errors"""
        errors = []
        if not self.query_id:
            errors.append("Query ID must reference a valid query")
        if self.retrieval_time_ms < 0:
            errors.append("Retrieval time must be a positive number")
        return errors


@dataclass
class ValidationTestCase:
    """
    A predefined query with expected retrieval results used to validate system accuracy
    """
    test_case_id: str
    query: Query
    expected_top_k: int = 5
    expected_chunks: List[str] = field(default_factory=list)
    test_category: str = "accuracy"  # accuracy, performance, metadata
    pass_threshold: float = 0.95

    def validate(self) -> List[str]:
        """Validate the test case and return a list of validation errors"""
        errors = []
        if not self.test_case_id:
            errors.append("Test case ID must be unique")
        if self.pass_threshold < 0 or self.pass_threshold > 1:
            errors.append("Pass threshold must be between 0 and 1 for accuracy tests")
        if self.expected_top_k <= 0:
            errors.append("Expected top-k must be a positive integer")
        return errors


@dataclass
class QualityMetric:
    """
    Measurable data about the retrieval quality and system performance
    """
    metric_id: str
    metric_type: str  # accuracy, latency, metadata_integrity
    value: float
    threshold: float
    timestamp: datetime = field(default_factory=datetime.now)
    context: Optional[str] = None

    def validate(self) -> List[str]:
        """Validate the quality metric and return a list of validation errors"""
        errors = []
        valid_types = ["accuracy", "latency", "metadata_integrity"]
        if self.metric_type not in valid_types:
            errors.append(f"Metric type must be one of {valid_types}")
        if self.timestamp > datetime.now():
            errors.append("Timestamp must be in the past or present")
        return errors


@dataclass
class ErrorLogEntry:
    """
    Record of errors encountered during validation process
    """
    log_id: str
    error_type: ErrorType
    description: str
    timestamp: datetime = field(default_factory=datetime.now)
    query_id: Optional[str] = None
    chunk_id: Optional[str] = None

    def validate(self) -> List[str]:
        """Validate the error log entry and return a list of validation errors"""
        errors = []
        if not self.description.strip():
            errors.append("Description must not be empty")
        if self.timestamp > datetime.now():
            errors.append("Timestamp must be in the past or present")
        return errors


@dataclass
class QueryRequest:
    """
    Request model for validation API
    """
    query_text: str
    top_k: int = 5
    expected_chunks: Optional[List[str]] = None


@dataclass
class ChunkResult:
    """
    Result model for individual chunk in retrieval response
    """
    chunk_id: str
    text: str
    url: str
    chunk_index: int
    similarity_score: float


@dataclass
class AccuracyMetrics:
    """
    Accuracy metrics model for validation response
    """
    precision_at_k: float
    recall_at_k: float
    top_k_accuracy: float