#!/usr/bin/env python3
"""
Start Server Script for RAG Agent Backend

This script starts the FastAPI server for the RAG agent backend system.
"""
import uvicorn
import argparse
import os
from dotenv import load_dotenv


def main():
    # Load environment variables
    load_dotenv()

    parser = argparse.ArgumentParser(description="RAG Agent Backend Server")
    parser.add_argument("--host", type=str, default="0.0.0.0", help="Host to bind to")
    parser.add_argument("--port", type=int, default=8000, help="Port to bind to")
    parser.add_argument("--reload", action="store_true", help="Enable auto-reload on code changes")
    parser.add_argument("--workers", type=int, default=1, help="Number of worker processes")

    args = parser.parse_args()

    # Get the main application from the main module
    uvicorn.run(
        "src.rag_agent.main:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
        workers=args.workers,
        log_level="info"
    )


if __name__ == "__main__":
    main()