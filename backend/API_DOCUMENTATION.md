# API Documentation: RAG Chatbot Integration

## Base URL
`http://localhost:8000` (or your deployed URL)

## Authentication
No authentication required for API endpoints. Rate limited to 10 requests per minute per IP for search endpoints and 1 per minute for initialization.

## Endpoints

### GET /
**Description:** Root endpoint to check if the API is running
**Response:**
```json
{
  "message": "RAG Chatbot API is running!"
}
```

### GET /health
**Description:** Health check endpoint
**Response:**
```json
{
  "status": "healthy"
}
```

### POST /api/search
**Description:** Search across the entire book content
**Rate Limit:** 10 requests per minute per IP

**Request Body:**
```json
{
  "query": "string (required) - The question to search for",
  "top_k": "integer (optional, default: 5, max: 10) - Number of top results to return",
  "min_score": "float (optional, default: 0.5, range: 0.0-1.0) - Minimum similarity score threshold",
  "session_id": "string (optional) - Session ID for conversation context"
}
```

**Response:**
```json
{
  "query": "string - The original query",
  "results": [
    {
      "url": "string - Source URL of the content",
      "content": "string - Content snippet",
      "score": "float - Similarity score (0-1)",
      "confidence_percentage": "float - Confidence percentage (0-100)",
      "chunk_order": "integer (optional) - Order of the chunk in the original document"
    }
  ],
  "search_time": "float - Time taken for the search in seconds"
}
```

### POST /api/conversation-search
**Description:** Search with conversation context
**Rate Limit:** 10 requests per minute per IP

**Request Body:**
```json
{
  "query": "string (required) - The question to search for",
  "session_id": "string (required) - Session ID for conversation context",
  "top_k": "integer (optional, default: 5, max: 10) - Number of top results to return",
  "min_score": "float (optional, default: 0.5, range: 0.0-1.0) - Minimum similarity score threshold"
}
```

**Response:**
```json
{
  "query": "string - The original query",
  "results": [
    {
      "url": "string - Source URL of the content",
      "content": "string - Content snippet",
      "score": "float - Similarity score (0-1)",
      "confidence_percentage": "float - Confidence percentage (0-100)",
      "chunk_order": "integer (optional) - Order of the chunk in the original document"
    }
  ],
  "search_time": "float - Time taken for the search in seconds"
}
```

### GET /api/conversation/{session_id}
**Description:** Get conversation history for a session

**Response:**
```json
{
  "session_id": "string - The session ID",
  "created_at": "string - Creation timestamp",
  "updated_at": "string - Last update timestamp",
  "history": [
    {
      "role": "string - 'user' or 'assistant'",
      "content": "string - Message content",
      "timestamp": "string - Message timestamp",
      "citations": "array - Citations related to the message"
    }
  ]
}
```

### DELETE /api/conversation/{session_id}
**Description:** Clear conversation history for a session

**Response:**
```json
{
  "status": "success",
  "message": "string - Confirmation message"
}
```

### POST /api/initialize
**Description:** Initialize the RAG system by crawling, extracting, chunking, and storing
**Rate Limit:** 1 request per minute per IP

**Response:**
```json
{
  "status": "completed",
  "total_urls_processed": "integer - Number of URLs processed",
  "total_chunks_saved": "integer - Number of chunks saved to vector database",
  "processing_time_seconds": "float - Time taken for initialization",
  "message": "string - Status message",
  "smoke_test_results": "object - Results of smoke tests"
}
```

### POST /api/search-selected-text
**Description:** Search focused on selected text context
**Rate Limit:** 10 requests per minute per IP

**Request Body:**
```json
{
  "selected_text": "string (required) - The text that was selected by the user",
  "query": "string (required) - Question about the selected text",
  "top_k": "integer (optional, default: 3, max: 5) - Number of top results to return",
  "min_score": "float (optional, default: 0.3, range: 0.0-1.0) - Minimum similarity score threshold"
}
```

**Response:**
```json
{
  "query": "string - The enhanced query including the selected text",
  "results": [
    {
      "url": "string - Source URL of the content",
      "content": "string - Content snippet",
      "score": "float - Similarity score (0-1)",
      "confidence_percentage": "float - Confidence percentage (0-100)",
      "chunk_order": "integer (optional) - Order of the chunk in the original document"
    }
  ],
  "search_time": "float - Time taken for the search in seconds"
}
```

## Error Responses

All error responses follow this format:
```json
{
  "detail": "string - Error message"
}
```

## Rate Limits

- Search endpoints: 10 requests per minute per IP
- Initialization endpoint: 1 request per minute per IP (to prevent abuse)

## Response Time Expectations

- Search requests: Should complete within 5 seconds during normal load
- Initialization: May take several minutes depending on site size