# API Contract: /ask Endpoint

## Overview
The `/ask` endpoint provides question answering functionality using the RAG system. It accepts a question and returns a contextual answer with sources and confidence indicators.

## Endpoint Details
- **Method**: POST
- **Path**: `/api/v1/ask`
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
  "question": {
    "type": "string",
    "minLength": 1,
    "maxLength": 10000,
    "description": "The user's question text",
    "example": "What are the key principles of humanoid robotics?"
  },
  "max_tokens": {
    "type": "integer",
    "minimum": 1,
    "maximum": 4000,
    "default": 500,
    "description": "Maximum number of tokens in the response"
  },
  "temperature": {
    "type": "number",
    "minimum": 0.0,
    "maximum": 2.0,
    "default": 0.7,
    "description": "Sampling temperature for the agent"
  }
}
```

### Example Request
```json
{
  "question": "What are the key principles of humanoid robotics?",
  "max_tokens": 500,
  "temperature": 0.7
}
```

## Response Format

### Success Response (200 OK)
```json
{
  "answer_id": {
    "type": "string",
    "description": "Unique identifier for this answer",
    "example": "uuid-string"
  },
  "answer": {
    "type": "string",
    "description": "The agent's response to the question",
    "example": "The key principles of humanoid robotics include anthropomorphic design..."
  },
  "confidence_score": {
    "type": "number",
    "minimum": 0.0,
    "maximum": 1.0,
    "description": "Confidence indicator between 0 and 1",
    "example": 0.85
  },
  "sources": {
    "type": "array",
    "items": {
      "type": "object",
      "properties": {
        "chunk_id": {
          "type": "string",
          "description": "Unique identifier of the source chunk"
        },
        "url": {
          "type": "string",
          "description": "URL of the source document"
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
  "metadata": {
    "type": "object",
    "properties": {
      "retrieval_time_ms": {
        "type": "number",
        "minimum": 0,
        "description": "Time taken for retrieval in milliseconds"
      },
      "agent_processing_time_ms": {
        "type": "number",
        "minimum": 0,
        "description": "Time taken for agent processing in milliseconds"
      },
      "total_processing_time_ms": {
        "type": "number",
        "minimum": 0,
        "description": "Total processing time in milliseconds"
      },
      "retrieved_chunks_count": {
        "type": "integer",
        "minimum": 0,
        "description": "Number of chunks retrieved"
      },
      "model_used": {
        "type": "string",
        "description": "Name of the model used for processing"
      }
    }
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
  "answer_id": "123e4567-e89b-12d3-a456-426614174000",
  "answer": "The key principles of humanoid robotics include anthropomorphic design, bipedal locomotion, and human-like interaction capabilities.",
  "confidence_score": 0.85,
  "sources": [
    {
      "chunk_id": "chunk_001",
      "url": "https://example.com/book/chapter1",
      "similarity_score": 0.92
    }
  ],
  "metadata": {
    "retrieval_time_ms": 215.5,
    "agent_processing_time_ms": 1200.3,
    "total_processing_time_ms": 1415.8,
    "retrieved_chunks_count": 1,
    "model_used": "gpt-4o-mini"
  },
  "timestamp": "2025-12-16T10:30:00.123Z"
}
```

### Error Responses

#### 400 Bad Request
```json
{
  "error": "validation_error",
  "message": "Question cannot be empty",
  "details": "The question field is required and must be at least 1 character long"
}
```

#### 422 Validation Error
```json
{
  "detail": [
    {
      "loc": ["body", "question"],
      "msg": "Question must be at least 3 characters long",
      "type": "value_error"
    }
  ]
}
```

#### 500 Internal Server Error
```json
{
  "error": "internal_error",
  "message": "Error processing question: [specific error message]",
  "details": "An unexpected error occurred while processing your request"
}
```

#### 503 Service Unavailable
```json
{
  "error": "service_unavailable",
  "message": "OpenAI service is temporarily unavailable",
  "details": "The AI service is currently not responding, please try again later"
}
```

## Frontend Implementation Requirements

### Request Validation
- Validate question length (1-10000 characters) before sending
- Ensure max_tokens is within valid range (1-4000)
- Ensure temperature is within valid range (0.0-2.0)

### Response Handling
- Parse confidence_score to determine response quality
- Display sources with clickable links
- Extract metadata for performance monitoring
- Handle different error types appropriately

### Error Handling Strategy
- Network errors: Show user-friendly message with retry option
- Validation errors: Show specific validation feedback
- Service errors: Provide alternative options or explanations
- Timeout errors: Implement appropriate timeout handling

## Performance Considerations
- Expected response time: < 5 seconds for most queries
- Implement loading indicators during request processing
- Consider streaming response if supported by backend
- Cache responses for repeated queries if applicable