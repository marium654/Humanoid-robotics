"""
Error logging module for RAG pipeline validation.

This module provides comprehensive error logging for missing vectors,
malformed metadata, or low-quality matches during validation.
"""
import logging
import json
from datetime import datetime
from typing import Optional, Dict, Any, List
from pathlib import Path

from .models import ErrorLogEntry, ErrorType


class ErrorLogger:
    """
    A class to handle comprehensive error logging for RAG pipeline validation.
    """

    def __init__(self, log_file: Optional[str] = None):
        """
        Initialize the ErrorLogger.

        Args:
            log_file: Optional file path to write logs to. If None, uses default location.
        """
        self.logger = logging.getLogger(__name__)
        self.logger.setLevel(logging.INFO)

        # Create file handler if log_file is provided or use default
        if log_file is None:
            log_file = "logs/validation_errors.log"

        # Create logs directory if it doesn't exist
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)

        # Add file handler
        if not self.logger.handlers:
            file_handler = logging.FileHandler(log_file)
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)

        self.log_file = log_file
        self._error_entries: List[ErrorLogEntry] = []

    def log_missing_vector_error(self, query_id: str, vector_id: str, description: str = ""):
        """
        Log an error for missing vectors in Qdrant.

        Args:
            query_id: ID of the query that caused the missing vector error
            vector_id: ID of the missing vector
            description: Additional description of the error
        """
        error_entry = ErrorLogEntry(
            log_id=f"err_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}",
            error_type=ErrorType.MISSING_VECTOR,
            description=f"Missing vector with ID '{vector_id}' for query '{query_id}'. {description}".strip(),
            query_id=query_id,
            chunk_id=vector_id,
            timestamp=datetime.now()
        )

        self._log_error_entry(error_entry)

    def log_malformed_metadata_error(self, chunk_id: str, metadata: Dict[str, Any],
                                   description: str = ""):
        """
        Log an error for malformed metadata in retrieved chunks.

        Args:
            chunk_id: ID of the chunk with malformed metadata
            metadata: The malformed metadata
            description: Additional description of the error
        """
        error_entry = ErrorLogEntry(
            log_id=f"err_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}",
            error_type=ErrorType.MALFORMED_METADATA,
            description=f"Malformed metadata for chunk '{chunk_id}'. {description} - Metadata: {json.dumps(metadata)}",
            chunk_id=chunk_id,
            timestamp=datetime.now()
        )

        self._log_error_entry(error_entry)

    def log_low_quality_match_error(self, query_id: str, chunk_id: str, score: float,
                                  threshold: float, description: str = ""):
        """
        Log an error for low-quality matches during retrieval.

        Args:
            query_id: ID of the query that resulted in low-quality match
            chunk_id: ID of the chunk with low similarity score
            score: The actual similarity score
            threshold: The minimum required score
            description: Additional description of the error
        """
        error_entry = ErrorLogEntry(
            log_id=f"err_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}",
            error_type=ErrorType.LOW_QUALITY_MATCH,
            description=f"Low-quality match for query '{query_id}', chunk '{chunk_id}'. "
                       f"Score: {score:.4f}, Threshold: {threshold:.4f}. {description}".strip(),
            query_id=query_id,
            chunk_id=chunk_id,
            timestamp=datetime.now()
        )

        self._log_error_entry(error_entry)

    def log_connection_error(self, service_name: str, description: str = ""):
        """
        Log an error for connection failures to external services.

        Args:
            service_name: Name of the service that failed to connect
            description: Additional description of the error
        """
        error_entry = ErrorLogEntry(
            log_id=f"err_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}",
            error_type=ErrorType.CONNECTION_ERROR,
            description=f"Connection error to {service_name}. {description}".strip(),
            timestamp=datetime.now()
        )

        self._log_error_entry(error_entry)

    def log_retrieval_error(self, query_id: str, description: str = ""):
        """
        Log a general retrieval error.

        Args:
            query_id: ID of the query that failed to retrieve
            description: Additional description of the error
        """
        error_entry = ErrorLogEntry(
            log_id=f"err_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}",
            error_type=ErrorType.RETRIEVAL_FAILED,
            description=f"Retrieval failed for query '{query_id}'. {description}".strip(),
            query_id=query_id,
            timestamp=datetime.now()
        )

        self._log_error_entry(error_entry)

    def _log_error_entry(self, error_entry: ErrorLogEntry):
        """
        Internal method to log an error entry to both the logger and the internal list.

        Args:
            error_entry: The ErrorLogEntry to log
        """
        # Add to internal list for potential later retrieval
        self._error_entries.append(error_entry)

        # Log to file
        if error_entry.error_type == ErrorType.MISSING_VECTOR:
            self.logger.warning(f"MISSING_VECTOR: {error_entry.description}")
        elif error_entry.error_type == ErrorType.MALFORMED_METADATA:
            self.logger.warning(f"MALFORMED_METADATA: {error_entry.description}")
        elif error_entry.error_type == ErrorType.LOW_QUALITY_MATCH:
            self.logger.warning(f"LOW_QUALITY_MATCH: {error_entry.description}")
        elif error_entry.error_type == ErrorType.CONNECTION_ERROR:
            self.logger.error(f"CONNECTION_ERROR: {error_entry.description}")
        elif error_entry.error_type == ErrorType.RETRIEVAL_FAILED:
            self.logger.error(f"RETRIEVAL_FAILED: {error_entry.description}")
        else:
            self.logger.error(f"UNKNOWN_ERROR: {error_entry.description}")

    def get_errors_by_type(self, error_type: ErrorType) -> List[ErrorLogEntry]:
        """
        Get all errors of a specific type.

        Args:
            error_type: The type of error to filter by

        Returns:
            List of ErrorLogEntry objects of the specified type
        """
        return [entry for entry in self._error_entries if entry.error_type == error_type]

    def get_recent_errors(self, count: int = 10) -> List[ErrorLogEntry]:
        """
        Get the most recent errors.

        Args:
            count: Number of recent errors to return (default: 10)

        Returns:
            List of the most recent ErrorLogEntry objects
        """
        return self._error_entries[-count:] if len(self._error_entries) >= count else self._error_entries

    def get_error_summary(self) -> Dict[str, int]:
        """
        Get a summary of error counts by type.

        Returns:
            Dictionary with error type names as keys and counts as values
        """
        summary = {}
        for entry in self._error_entries:
            error_type_name = entry.error_type.value
            summary[error_type_name] = summary.get(error_type_name, 0) + 1
        return summary

    def clear_errors(self):
        """
        Clear all stored error entries from memory.
        """
        self._error_entries.clear()

    def export_error_log(self, export_path: str):
        """
        Export error logs to a JSON file.

        Args:
            export_path: Path to export the error log to
        """
        export_data = {
            "export_timestamp": datetime.now().isoformat(),
            "total_errors": len(self._error_entries),
            "errors": [
                {
                    "log_id": entry.log_id,
                    "error_type": entry.error_type.value,
                    "description": entry.description,
                    "timestamp": entry.timestamp.isoformat(),
                    "query_id": entry.query_id,
                    "chunk_id": entry.chunk_id
                }
                for entry in self._error_entries
            ]
        }

        with open(export_path, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)

    def has_errors(self) -> bool:
        """
        Check if there are any logged errors.

        Returns:
            True if there are logged errors, False otherwise
        """
        return len(self._error_entries) > 0

    def has_critical_errors(self) -> bool:
        """
        Check if there are any critical errors (connection or retrieval failures).

        Returns:
            True if there are critical errors, False otherwise
        """
        critical_types = [ErrorType.CONNECTION_ERROR, ErrorType.RETRIEVAL_FAILED]
        return any(entry.error_type in critical_types for entry in self._error_entries)


# Global error logger instance
error_logger = ErrorLogger()