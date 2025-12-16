# Quickstart Guide: RAG Pipeline Spec 3: Agent Construction & FastAPI Backend

**Feature**: RAG Pipeline Spec 3: Agent Construction & FastAPI Backend
**Date**: 2025-12-16
**Input**: Feature specification from `/specs/3-rag-agent-backend/spec.md`

## Overview

This guide provides instructions for setting up, configuring, and running the RAG agent backend system. The system integrates OpenAI Agents SDK with Qdrant vector store to provide intelligent question answering capabilities.

## Prerequisites

- Python 3.8 or higher
- UV package manager (for dependency management)
- OpenAI API key
- Qdrant Cloud account and API key
- Cohere API key (from previous specs)

## Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd <repository-name>
```

### 2. Set up Virtual Environment with UV

```bash
# Install UV if not already installed
pip install uv

# Create and activate virtual environment
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 3. Install Dependencies

```bash
uv pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root with the following variables:

```env
OPENAI_API_KEY=your_openai_api_key_here
QDRANT_URL=your_qdrant_url_here
QDRANT_API_KEY=your_qdrant_api_key_here
COHERE_API_KEY=your_cohere_api_key_here
COLLECTION_NAME=your_collection_name_from_previous_specs
UV_ENVIRONMENT=enabled
```

## Running the Application

### 1. Start the FastAPI Server

```bash
# Method 1: Using the start script
python scripts/start_server.py

# Method 2: Direct with uvicorn
uvicorn src.rag_agent.main:app --host 0.0.0.0 --port 8000 --reload
```

### 2. Verify the Service is Running

Check the health endpoint:
```bash
curl http://localhost:8000/health
```

## API Usage Examples

### Ask a Question

```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What are the key principles of humanoid robotics?",
    "max_tokens": 500,
    "temperature": 0.7
  }'
```

### Check System Health

```bash
curl http://localhost:8000/health
```

### Direct Retrieval (Optional)

```bash
curl -X POST http://localhost:8000/retrieve \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What are the key principles of humanoid robotics?",
    "top_k": 5
  }'
```

## Configuration Options

### Environment Variables

- `OPENAI_API_KEY`: API key for OpenAI services
- `QDRANT_URL`: URL for Qdrant vector store
- `QDRANT_API_KEY`: API key for Qdrant (if required)
- `COHERE_API_KEY`: API key for Cohere embedding service
- `COLLECTION_NAME`: Name of the Qdrant collection to search
- `AGENT_MODEL`: OpenAI model to use (default: gpt-4-turbo)
- `MAX_TOKENS_DEFAULT`: Default max tokens for responses (default: 500)
- `TEMPERATURE_DEFAULT`: Default temperature for responses (default: 0.7)
- `TOP_K_DEFAULT`: Default number of results to retrieve (default: 5)

## Testing the System

### Run Unit Tests

```bash
python -m pytest tests/rag_agent_tests/
```

### Run Specific Test Suites

```bash
# Test agent functionality
python -m pytest tests/rag_agent_tests/test_agent.py

# Test API endpoints
python -m pytest tests/rag_agent_tests/test_api.py

# Test retrieval functionality
python -m pytest tests/rag_agent_tests/test_retrieval.py
```

## Performance Tuning

### Optimizing Response Time

1. **Adjust TOP_K value**: Lower values (3-5) for faster retrieval
2. **Optimize agent parameters**: Lower temperature for more consistent responses
3. **Monitor API usage**: Ensure you're not hitting rate limits

### Monitoring

The system logs include:
- Request/response times
- Confidence scores
- Retrieval statistics
- Error information

## Troubleshooting

### Common Issues

1. **API Connection Errors**:
   - Verify all API keys are correct
   - Check network connectivity to external services
   - Confirm Qdrant collection exists

2. **Slow Response Times**:
   - Check if external APIs are responding slowly
   - Verify Qdrant indexing is optimized
   - Review the number of retrieved chunks (top_k)

3. **Low Confidence Answers**:
   - Verify embeddings in Qdrant are properly indexed
   - Check if the question matches available content
   - Review embedding quality from previous specs

### Log Files

- Main application logs: `logs/rag_agent.log`
- Error logs: `logs/error.log`
- Performance logs: `logs/performance.log`

## Next Steps

1. Integrate with frontend UI (Spec 4)
2. Add advanced caching mechanisms
3. Implement monitoring dashboard
4. Deploy to production environment