# Data Model: RAG Pipeline Spec 4: Frontend Integration with Backend

## Frontend Data Models

### ChatMessage
**Description**: Represents a single message in the chat conversation

**Fields**:
- `id` (string): Unique identifier for the message
- `content` (string): The text content of the message
- `sender` (enum): "user" | "system" | "assistant"
- `timestamp` (Date): When the message was created
- `status` (enum): "sending" | "sent" | "error" | "delivered"
- `confidence` (number, optional): Confidence score (0-1) for system responses
- `sources` (Array<Source>, optional): Sources used for system responses

### Source
**Description**: Represents a source document chunk used in a response

**Fields**:
- `chunkId` (string): Unique identifier of the source chunk
- `url` (string): URL of the source document
- `similarityScore` (number): Similarity score between 0 and 1
- `text` (string, optional): Text snippet from the source

### QueryContext
**Description**: Information about the current query being made

**Fields**:
- `queryText` (string): The user's question
- `selectedText` (string, optional): Text selected by the user (for selected-text queries)
- `pageContext` (string, optional): URL or identifier of the current page
- `queryType` (enum): "full-book" | "selected-text"
- `maxTokens` (number, optional): Maximum tokens for response (default: 500)
- `temperature` (number, optional): Temperature for response generation (default: 0.7)

### ChatState
**Description**: Current state of the chat interface

**Fields**:
- `messages` (Array<ChatMessage>): List of messages in the conversation
- `isLoading` (boolean): Whether a response is currently being generated
- `error` (string, optional): Any current error message
- `selectedText` (string, optional): Currently selected text on the page
- `isChatOpen` (boolean): Whether the chat interface is visible
- `backendStatus` (enum): "connected" | "disconnected" | "error"

### ApiResponse
**Description**: Structure of responses from the backend API

**Fields** (for /ask endpoint):
- `answerId` (string): Unique identifier for this answer
- `answer` (string): The agent's response to the question
- `confidenceScore` (number): Confidence indicator between 0 and 1
- `sources` (Array<Source>): List of sources used to generate the answer
- `metadata` (object):
  - `retrievalTimeMs` (number): Time taken for retrieval in milliseconds
  - `agentProcessingTimeMs` (number): Time taken for agent processing
  - `totalProcessingTimeMs` (number): Total processing time
  - `retrievedChunksCount` (number): Number of chunks retrieved
  - `modelUsed` (string): Name of the model used
- `timestamp` (string): ISO 8601 timestamp of the response

### RetrieveResponse
**Description**: Structure of responses from the retrieve endpoint

**Fields**:
- `queryId` (string): Unique identifier for this query
- `retrievedChunks` (Array<Chunk>): Retrieved document chunks
- `retrievalTimeMs` (number): Time taken for retrieval in milliseconds
- `totalChunksFound` (number): Total number of chunks found
- `timestamp` (string): ISO 8601 timestamp of the response

### Chunk
**Description**: A document chunk from retrieval

**Fields**:
- `chunkId` (string): Unique identifier of the chunk
- `text` (string): The text content of the chunk
- `url` (string): Source URL of the chunk
- `chunkIndex` (number): Position of the chunk in the source document
- `similarityScore` (number): Similarity score between 0 and 1

## Validation Rules

### ChatMessage Validation
- `content` must be 1-2000 characters
- `sender` must be one of the allowed values
- `timestamp` must be a valid date
- `confidence` (if present) must be between 0 and 1

### QueryContext Validation
- `queryText` must be 3-10000 characters
- `selectedText` (if present) must be 1-5000 characters
- `maxTokens` must be 1-4000
- `temperature` must be 0.0-2.0

### Source Validation
- `chunkId` must be a non-empty string
- `url` must be a valid URL format
- `similarityScore` must be between 0 and 1

## State Transitions

### ChatMessage Status Transitions
```
sending → sent
sending → error
sent → delivered
```

### ChatState Transitions
```
initial → chat_opened (user opens chat)
chat_opened → query_sent (user submits query)
query_sent → loading_response (waiting for backend)
loading_response → response_received (successful response)
loading_response → error_state (backend error)
response_received → next_query (user submits another query)
```

## Relationships

### ChatMessage to Source
- One ChatMessage (system type) can reference multiple Sources
- Sources are optional for user messages
- Sources are required for system messages with retrieved content

### QueryContext to ChatMessage
- Each QueryContext results in one user ChatMessage
- Each QueryContext may result in one system ChatMessage (response)
- QueryContext contains the parameters that generated the messages