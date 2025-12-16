# Research Findings: RAG Chatbot Integration

## R01: Qdrant Cloud Setup

**Decision**: Qdrant Cloud requires endpoint URL and API key for authentication
**Rationale**: Qdrant Cloud provides hosted vector database service with REST and gRPC APIs
**Alternatives considered**:
- Self-hosted Qdrant instance
- Alternative vector databases (Pinecone, Weaviate)

**Details**:
- Qdrant Cloud endpoint format: `https://<cluster-name>.<region>.qdrant.tech:6333`
- Authentication: API key passed in `api-key` header
- For this implementation, we'll use environment variable for the endpoint

## R02: Cohere API Integration

**Decision**: Use Cohere's embed-multilingual-v2.0 model for text embeddings
**Rationale**: This model supports multiple languages and provides good performance for RAG applications
**Alternatives considered**:
- OpenAI embeddings (text-embedding-ada-002)
- Sentence Transformers (all-MiniLM-L6-v2)

**Details**:
- Model: `embed-multilingual-v2.0`
- Input type: "search_document" for content and "search_query" for queries
- API key configured via COHERE_API_KEY environment variable

## R03: Text Chunking Strategy

**Decision**: Use tokenization with overlap to chunk text at ≤1500 token boundaries
**Rationale**: Maintains context while respecting token limits
**Alternatives considered**:
- Character-based chunking
- Sentence-based chunking

**Details**:
- Use tiktoken library for token counting (compatible with OpenAI models)
- Target 1200-1500 tokens per chunk to allow for overlap
- 200-token overlap between chunks to maintain context
- Split on sentence boundaries when possible

## R04: Deployment Strategy

**Decision**: Backend service will be deployed separately, with frontend integration via API calls
**Rationale**: Separation of concerns allows independent scaling and maintenance
**Alternatives considered**:
- Embedding service directly in Docusaurus
- Serverless functions for processing

**Details**:
- Backend: FastAPI service deployed to cloud platform (Vercel, Railway, or similar)
- Frontend: JavaScript integration with Docusaurus site to call backend API
- API endpoint: `/api/rag-search` for search functionality