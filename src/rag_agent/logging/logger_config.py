"""
Logging Configuration for RAG Agent Backend

This module configures logging for the RAG agent backend system.
"""
import logging
import os
from datetime import datetime
from pathlib import Path


def setup_logging():
    """
    Set up logging configuration for the RAG agent backend
    """
    # Create logs directory if it doesn't exist
    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)

    # Create a custom formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Create console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    # Create file handler for general logs
    general_log_file = logs_dir / f"rag_agent_{datetime.now().strftime('%Y%m%d')}.log"
    file_handler = logging.FileHandler(general_log_file)
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)

    # Create file handler for error logs
    error_log_file = logs_dir / f"error_{datetime.now().strftime('%Y%m%d')}.log"
    error_handler = logging.FileHandler(error_log_file)
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(formatter)

    # Create file handler for performance logs
    perf_log_file = logs_dir / f"performance_{datetime.now().strftime('%Y%m%d')}.log"
    perf_handler = logging.FileHandler(perf_log_file)
    perf_handler.setLevel(logging.INFO)
    perf_handler.setFormatter(formatter)

    # Get the root logger and configure it
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)
    root_logger.addHandler(error_handler)
    root_logger.addHandler(perf_handler)

    # Also configure specific loggers
    rag_agent_logger = logging.getLogger('rag_agent')
    rag_agent_logger.setLevel(logging.INFO)

    retrieval_logger = logging.getLogger('rag_agent.retrieval')
    retrieval_logger.setLevel(logging.INFO)

    agent_logger = logging.getLogger('rag_agent.agent')
    agent_logger.setLevel(logging.INFO)

    api_logger = logging.getLogger('rag_agent.api')
    api_logger.setLevel(logging.INFO)

    logging.info("Logging configuration completed")


def get_logger(name: str) -> logging.Logger:
    """
    Get a configured logger instance

    Args:
        name: Name of the logger

    Returns:
        Configured logger instance
    """
    return logging.getLogger(name)


# Call setup when module is imported
setup_logging()