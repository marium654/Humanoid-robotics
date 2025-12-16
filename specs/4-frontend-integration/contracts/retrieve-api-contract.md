# API Contract: /retrieve Endpoint

## Overview
The `/retrieve` endpoint provides direct access to the vector store retrieval functionality. It accepts a query and returns relevant document chunks with similarity scores, primarily used for selected-text queries.

## Endpoint Details
- **Method**: POST
- **Path**: `/api/v1/retrieve`
- **Base URL**: Configurable (typically backend API URL)
- **Authentication**: None required (may change based on deployment)

## Request Format

### Headers
```
Content-Type: application/json
```

### Body Schema
```json
{
  "query": {
    "type": "string",
    "minLength": 1,
    "maxLength": 10000,
    "description": "The query text to search for",
    "example": "bipedal locomotion in humanoid robots"
  },
  "top_k": {
    "type": "integer",
    "minimum": 1,
    "maximum": 20,
    "default": 5,
    "description": "Number of top results to retrieve"
  },
  "min_similarity_score": {
    "type": "number",
    "minimum": 0.0,
    "maximum": 1.0,
    "default": 0.5,
    "description": "Minimum similarity threshold"
  }
}
```

### Example Request
```json
{
  "query": "bipedal locomotion in humanoid robots",
  "top_k": 5,
  "min_similarity_score": 0.5
}
```

## Response Format

### Success Response (200 OK)
```json
{
  "query_id": {
    "type": "string",
    "description": "Unique identifier for this query",
    "example": "uuid-string"
  },
  "retrieved_chunks": {
    "type": "array",
    "items": {
      "type": "object",
      "properties": {
        "chunk_id": {
          "type": "string",
          "description": "Unique identifier of the chunk"
        },
        "text": {
          "type": "string",
          "description": "The text content of the chunk"
        },
        "url": {
          "type": "string",
          "description": "Source URL of the chunk"
        },
        "chunk_index": {
          "type": "integer",
          "description": "Position of the chunk in the source document"
        },
        "similarity_score": {
          "type": "number",
          "minimum": 0.0,
          "maximum": 1.0,
          "description": "Similarity score between 0 and 1"
        }
      }
    }
  },
  "retrieval_time_ms": {
    "type": "number",
    "minimum": 0,
    "description": "Time taken for retrieval in milliseconds"
  },
  "total_chunks_found": {
    "type": "integer",
    "minimum": 0,
    "description": "Total number of chunks found"
  },
  "timestamp": {
    "type": "string",
    "format": "date-time",
    "description": "ISO 8601 timestamp of the response"
  }
}
```

### Example Success Response
```json
{
  "query_id": "123e4567-e89b-12d3-a456-426614174001",
  "retrieved_chunks": [
    {
      "chunk_id": "chunk_001",
      "text": "Bipedal locomotion is a key challenge in humanoid robotics, requiring complex control algorithms...",
      "url": "https://example.com/book/chapter2",
      "chunk_index": 1,
      "similarity_score": 0.88
    }
  ],
  "retrieval_time_ms": 150.2,
  "total_chunks_found": 1,
  "timestamp": "2025-12-16T10:30:00.123Z"
}
```

### Error Responses

#### 400 Bad Request
```json
{
  "error": "validation_error",
  "message": "Query cannot be empty",
  "details": "The query field is required and must be at least 1 character long"
}
```

#### 422 Validation Error
```json
{
  "detail": [
    {
      "loc": ["body", "query"],
      "msg": "Query must be at least 3 characters long",
      "type": "value_error"
    }
  ]
}
```

#### 500 Internal Server Error
```json
{
  "error": "internal_error",
  "message": "Error during retrieval: [specific error message]",
  "details": "An unexpected error occurred while retrieving documents"
}
```

## Frontend Implementation Requirements

### Request Validation
- Validate query length (1-10000 characters) before sending
- Ensure top_k is within valid range (1-20)
- Ensure min_similarity_score is within valid range (0.0-1.0)

### Response Handling
- Process retrieved_chunks to display relevant content
- Use similarity_score to indicate relevance to user
- Extract metadata for performance monitoring
- Handle cases where no chunks are returned

### Error Handling Strategy
- Network errors: Show user-friendly message with retry option
- Validation errors: Show specific validation feedback
- Service errors: Provide alternative options or explanations
- Empty results: Inform user that no relevant content was found

## Use Cases

### Selected-Text Queries
- Extract selected text from the current page
- Formulate a query based on the selected text and user's question
- Use this endpoint to retrieve contextually relevant chunks
- Pass retrieved chunks to the AI for response generation

### Direct Retrieval
- Allow users to search for specific content across the book
- Display retrieved chunks with source information
- Enable users to navigate to source documents

## Performance Considerations
- Expected response time: < 2 seconds for retrieval operations
- Implement loading indicators during request processing
- Consider caching frequently retrieved content
- Optimize query formulation to improve retrieval relevance