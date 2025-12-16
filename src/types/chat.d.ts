/**
 * TypeScript type definitions for the RAG Chat Interface
 */

// Represents a single message in the chat conversation
export interface ChatMessage {
  id: string;
  content: string;
  sender: 'user' | 'system' | 'assistant';
  timestamp: Date;
  status: 'sending' | 'sent' | 'error' | 'delivered';
  confidence?: number; // Confidence score (0-1) for system responses
  sources?: Source[]; // Sources used for system responses
}

// Represents a source document chunk used in a response
export interface Source {
  chunkId: string;
  url: string;
  similarityScore: number;
  text?: string; // Text snippet from the source
}

// Information about the current query being made
export interface QueryContext {
  queryText: string;
  selectedText?: string; // Text selected by the user (for selected-text queries)
  pageContext?: string; // URL or identifier of the current page
  queryType: 'full-book' | 'selected-text';
  maxTokens?: number; // Maximum tokens for response (default: 500)
  temperature?: number; // Temperature for response generation (default: 0.7)
}

// Current state of the chat interface
export interface ChatState {
  messages: ChatMessage[];
  isLoading: boolean;
  error?: string;
  selectedText?: string; // Currently selected text on the page
  isChatOpen: boolean;
  backendStatus: 'connected' | 'disconnected' | 'error';
}

// Structure of responses from the backend API for /ask endpoint
export interface ApiResponse {
  answerId: string;
  answer: string;
  confidenceScore: number;
  sources: Source[];
  metadata: {
    retrievalTimeMs: number;
    agentProcessingTimeMs: number;
    totalProcessingTimeMs: number;
    retrievedChunksCount: number;
    modelUsed: string;
  };
  timestamp: string; // ISO 8601 timestamp
}

// Structure of responses from the retrieve endpoint
export interface RetrieveResponse {
  queryId: string;
  retrievedChunks: Chunk[];
  retrievalTimeMs: number;
  totalChunksFound: number;
  timestamp: string; // ISO 8601 timestamp
}

// A document chunk from retrieval
export interface Chunk {
  chunkId: string;
  text: string;
  url: string;
  chunkIndex: number;
  similarityScore: number;
}