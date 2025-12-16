# Claude Agent Context for Humanoid Robotics RAG Integration

## Project Overview
- Project: Humanoid Robotics RAG System with Docusaurus Integration
- Features: Multiple specifications (1-4) implementing a complete RAG solution
- Purpose: Create a RAG system that answers questions based on humanoid robotics book content with embedded frontend chat

## Technology Stack
- Backend: Python with FastAPI, OpenAI API, Qdrant, Cohere API
- Frontend: React components for Docusaurus, JavaScript/CSS
- Package Management: UV
- Text Processing: BeautifulSoup4, tiktoken
- Deployment: GitHub Pages for frontend, containerized backend option
- Frontend Integration: Docusaurus site with embedded chat interface

## Key Components

### Backend System (Spec 3)
- FastAPI server with endpoints for /ask, /retrieve, and /health
- OpenAI Agent integration with custom retrieval tools
- Qdrant vector store for document retrieval
- Cohere API for embedding generation
- Comprehensive logging and performance metrics
- Confidence scoring for answers
- Unanswerable question detection

### Frontend System (Spec 4)
- Docusaurus-integrated chat interface
- Support for full-book and selected-text queries
- Real-time response streaming
- Confidence indicators and disclaimers
- Error handling and loading states
- GitHub Pages deployment compatibility

### Core Functions
- get_all_urls: Crawls Docusaurus site for all page URLs
- extract_text_from_url: Extracts clean text from given URL
- chunk_text: Splits text into ≤1500 token chunks
- embed: Generates embeddings using Cohere
- create_collection: Creates Qdrant collection named 'rag_embedding'
- save_chunk_to_qdrant: Saves chunks with metadata to Qdrant
- API endpoints for search and initialization
- Environment variables for API keys and configuration

## Architecture
- Vector database collection: 'rag_embedding'
- Chunk metadata includes: URL, content, chunk_order, additional metadata
- API endpoints: /ask, /retrieve, /health with comprehensive request/response models
- Frontend-backend communication via HTTP requests
- Environment variables for API keys and configuration

## Data Flow
1. Crawl Docusaurus site to collect URLs (during indexing phase)
2. Extract text from each page
3. Chunk text (≤1500 tokens with overlap)
4. Generate embeddings using Cohere
5. Store in Qdrant with metadata
6. Frontend sends user queries to backend /ask endpoint
7. Backend retrieves relevant documents from Qdrant
8. Backend generates response using OpenAI API with retrieved context
9. Backend returns answer with confidence score and sources
10. Frontend displays response with confidence indicator and source attribution

## Security Considerations
- API keys should be properly secured
- Input validation implemented on both frontend and backend
- Rate limiting may be needed for production deployment
- CORS policies configured appropriately

## Performance Targets
- Response time under 5 seconds
- Frontend components load quickly on GitHub Pages
- Efficient vector search operations
- Optimized bundle sizes for web deployment

## Special Requirements
- Selected-text query functionality
- Confidence scoring for responses
- Unanswerable question detection
- Comprehensive error handling
- Accessibility compliance (WCAG 2.1 AA)