# Quickstart Guide: RAG Chatbot Integration

## Prerequisites

- Python 3.11+
- UV package manager
- Access to Cohere API (API key)
- Access to Qdrant Cloud (endpoint and API key)

## Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd <repository-name>
   ```

2. **Navigate to backend directory**
   ```bash
   cd backend
   ```

3. **Install UV package manager (if not already installed)**
   ```bash
   pip install uv
   ```

4. **Install dependencies using UV**
   ```bash
   uv sync
   ```

## Configuration

1. **Create .env file with required credentials**
   ```env
   COHERE_API_KEY=your_cohere_api_key_here
   QDRANT_URL=your_qdrant_cloud_url_here
   QDRANT_API_KEY=your_qdrant_api_key_here
   SITE_URL=https://vercel.com/marium-anwars-projects/humanoid-robotics
   MAX_TOKENS_PER_CHUNK=1500
   CHUNK_OVERLAP=200
   ```

## Running the System

### Option 1: Direct Python Execution
1. **Initialize the RAG system (this will crawl and index the site)**
   ```bash
   python main.py
   ```

2. **Start the API server**
   ```bash
   uvicorn main:app --reload
   ```

### Option 2: Using Docker (Recommended for Production)
1. **Build and run with Docker Compose**
   ```bash
   docker-compose up -d --build
   ```

2. **The service will be available at http://localhost:8000**

### Option 3: Using the Deployment Script
1. **Make the deployment script executable**
   ```bash
   chmod +x deploy.sh  # On Linux/Mac, on Windows use WSL or Git Bash
   ```

2. **Run the deployment script**
   ```bash
   ./deploy.sh
   ```

## API Usage

### Initialize the RAG System
First, you need to initialize the system by crawling and indexing the site:
```bash
curl -X POST "http://localhost:8000/api/initialize"
```

### Search for Content
Once initialized, you can search across the entire book:
```bash
curl -X POST "http://localhost:8000/api/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "your question here",
    "top_k": 5,
    "min_score": 0.5
  }'
```

### Search with Conversation Context
For multi-turn conversations:
```bash
curl -X POST "http://localhost:8000/api/conversation-search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "follow-up question",
    "session_id": "unique-session-id",
    "top_k": 5
  }'
```

### Search Selected Text
To search within the context of selected text:
```bash
curl -X POST "http://localhost:8000/api/search-selected-text" \
  -H "Content-Type: application/json" \
  -d '{
    "selected_text": "the text that was selected",
    "query": "question about the selected text",
    "top_k": 3
  }'
```

## API Documentation
Complete API documentation is available in `API_DOCUMENTATION.md` or via the auto-generated Swagger UI at `http://localhost:8000/docs`.

## Verification

The system includes several verification mechanisms:
- Health check endpoint at `/health`
- Initialization endpoint includes smoke tests
- All endpoints include rate limiting and error handling
- Comprehensive logging to `rag_chatbot.log`

## Environment Variables

- `COHERE_API_KEY`: Your Cohere API key for generating embeddings
- `QDRANT_URL`: Your Qdrant Cloud endpoint URL
- `QDRANT_API_KEY`: Your Qdrant Cloud API key
- `SITE_URL`: The URL of the Docusaurus site to index
- `MAX_TOKENS_PER_CHUNK`: Maximum tokens per text chunk (default: 1500)
- `CHUNK_OVERLAP`: Number of overlapping tokens between chunks (default: 200)

## Troubleshooting

1. **API Keys**: Ensure all API keys are valid and have the necessary permissions
2. **Network**: Verify that your system can access Cohere and Qdrant endpoints
3. **Rate Limits**: Be aware of rate limits (10 requests/minute for search, 1/minute for initialization)
4. **Logging**: Check `rag_chatbot.log` for detailed error information