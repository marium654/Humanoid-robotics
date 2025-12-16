# Data Model: RAG Chatbot Integration

## Entities

### Chunk
- **id**: str (primary key, unique identifier)
  - Format: UUID or URL + sequence number
  - Required: Yes
- **url**: str (source page URL)
  - Format: Valid HTTP/HTTPS URL
  - Required: Yes
- **content**: str (text content of the chunk)
  - Max length: Determined by tokenization (≤1500 tokens)
  - Required: Yes
- **embedding**: list[float] (vector representation)
  - Length: Determined by embedding model (1024 for Cohere embed-multilingual-v2.0)
  - Required: Yes
- **chunk_order**: int (sequence number within document)
  - Required: Yes
- **metadata**: dict (additional information)
  - Contains: {title, section, created_date, source_title}
  - Required: No

### Collection Schema (Qdrant)
- **Collection Name**: rag_embedding
- **Vector Size**: 1024 (for Cohere embed-multilingual-v2.0)
- **Distance Metric**: Cosine
- **Payload Schema**:
  - url: keyword
  - content: text
  - chunk_order: integer
  - metadata: object

### Search Query
- **query_text**: str (user's search query)
  - Required: Yes
- **top_k**: int (number of results to return)
  - Default: 5
  - Range: 1-10
- **min_score**: float (minimum similarity score)
  - Default: 0.5
  - Range: 0.0-1.0

## Relationships
- One Document (Docusaurus page) → Many Chunks
- One Chunk → One Embedding Vector
- Many Chunks → One Qdrant Collection