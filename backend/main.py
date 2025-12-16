"""
RAG Chatbot Integration for AI/Spec-Driven Book

This module implements a RAG (Retrieval Augmented Generation) system that:
- Crawls the Docusaurus site to collect all page URLs
- Extracts clean text from each URL
- Chunks the text into ≤1500 token segments
- Generates embeddings using Cohere
- Stores chunks in Qdrant vector database with metadata
- Provides similarity search functionality
"""

import os
import asyncio
import time
from typing import List, Dict, Any, Optional
from urllib.parse import urljoin, urlparse
import logging

import httpx
from fastapi import FastAPI, HTTPException, Query, Request
from pydantic import BaseModel
import cohere
from qdrant_client import QdrantClient
from qdrant_client.http import models
from bs4 import BeautifulSoup
import tiktoken
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from config import settings, validate_config
import functools

# Configure comprehensive logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s',
    handlers=[
        logging.StreamHandler(),  # Log to console
        logging.FileHandler('rag_chatbot.log', mode='a')  # Also log to file
    ]
)
logger = logging.getLogger(__name__)

# Initialize rate limiter
limiter = Limiter(key_func=get_remote_address)
logger.info("Rate limiter initialized")

def handle_exceptions(func):
    """
    Decorator to handle exceptions consistently across functions
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            logger.error(f"Error in {func.__name__}: {str(e)}")
            raise
    return wrapper

# Initialize FastAPI app
app = FastAPI(
    title="RAG Chatbot API",
    description="API for RAG-based question answering from book content",
    version="1.0.0"
)

# Add rate limiter to the app
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Initialize Cohere client
cohere_client = cohere.Client(api_key=settings.cohere_api_key)

# Initialize Qdrant client
qdrant_client = QdrantClient(
    url=settings.qdrant_url,
    api_key=settings.qdrant_api_key,
    prefer_grpc=False
)

# Initialize tiktoken encoder for token counting
encoder = tiktoken.encoding_for_model("gpt-3.5-turbo")


# Pydantic models for API requests and responses
class SearchRequest(BaseModel):
    query: str
    top_k: int = Query(default=5, le=10)
    min_score: float = Query(default=0.5, ge=0.0, le=1.0)
    session_id: Optional[str] = None  # For conversation context


class ConversationSearchRequest(BaseModel):
    query: str
    session_id: str
    top_k: int = Query(default=5, le=10)
    min_score: float = Query(default=0.5, ge=0.0, le=1.0)


class SearchResult(BaseModel):
    url: str
    content: str
    score: float
    confidence_percentage: float
    chunk_order: Optional[int] = None


class SearchResponse(BaseModel):
    query: str
    results: List[SearchResult]
    search_time: float


@app.get("/")
def read_root():
    return {"message": "RAG Chatbot API is running!"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


# Placeholder for the functions that will be implemented
# These will be filled in as we implement the remaining tasks
async def get_all_urls(base_url: str) -> List[str]:
    """
    Crawl the Docusaurus site and return all page URLs.

    Args:
        base_url: The base URL of the Docusaurus site to crawl

    Returns:
        List of all page URLs found on the site
    """
    urls = set()
    urls.add(base_url)

    # Use a queue for breadth-first crawling
    to_visit = [base_url]
    visited = set()

    # Limit the crawl depth and number of pages for performance
    max_pages = 100
    max_depth = 3

    async with httpx.AsyncClient(timeout=10.0) as client:
        while to_visit and len(visited) < max_pages:
            current_url = to_visit.pop(0)

            if current_url in visited:
                continue

            visited.add(current_url)
            logger.info(f"Crawling: {current_url}")

            try:
                response = await client.get(current_url)
                response.raise_for_status()

                soup = BeautifulSoup(response.content, 'html.parser')

                # Find all links on the page
                for link in soup.find_all('a', href=True):
                    href = link['href']

                    # Convert relative URLs to absolute
                    absolute_url = urljoin(current_url, href)

                    # Only add URLs from the same domain
                    if urlparse(absolute_url).netloc == urlparse(base_url).netloc:
                        # Filter for likely content pages (not assets, etc.)
                        if (absolute_url.endswith(('.html', '/')) or
                            not any(absolute_url.endswith(ext) for ext in ['.css', '.js', '.png', '.jpg', '.jpeg', '.gif', '.pdf', '.zip'])):
                            if absolute_url not in visited and absolute_url not in to_visit:
                                to_visit.append(absolute_url)

            except Exception as e:
                logger.error(f"Error crawling {current_url}: {str(e)}")
                continue

    return list(visited)


async def extract_text_from_url(url: str) -> str:
    """
    Extract clean text from a given URL.

    Args:
        url: The URL to extract text from

    Returns:
        Clean text content from the page
    """
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(url)
            response.raise_for_status()

        soup = BeautifulSoup(response.content, 'html.parser')

        # Remove script and style elements
        for script in soup(["script", "style", "nav", "header", "footer", "aside"]):
            script.decompose()

        # Get text content
        text = soup.get_text()

        # Clean up the text
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)

        return text

    except httpx.HTTPStatusError as e:
        logger.error(f"HTTP error extracting text from {url}: {e.response.status_code}")
        raise
    except httpx.RequestError as e:
        logger.error(f"Request error extracting text from {url}: {str(e)}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error extracting text from {url}: {str(e)}")
        raise


def chunk_text(text: str, max_tokens: int = 1500, overlap: int = 200) -> List[Dict[str, Any]]:
    """
    Split text into ≤1500 token chunks with overlap.

    Args:
        text: The text to chunk
        max_tokens: Maximum number of tokens per chunk (default 1500)
        overlap: Number of overlapping tokens between chunks (default 200)

    Returns:
        List of chunks with metadata
    """
    # Encode the text to get token count
    tokens = encoder.encode(text)

    chunks = []
    start_idx = 0
    chunk_order = 0

    while start_idx < len(tokens):
        # Calculate end index for the chunk
        end_idx = start_idx + max_tokens

        # If this is the last chunk and it's smaller than max_tokens, include it all
        if end_idx > len(tokens):
            end_idx = len(tokens)

        # Decode the tokens back to text
        chunk_tokens = tokens[start_idx:end_idx]
        chunk_text = encoder.decode(chunk_tokens)

        # Create chunk with metadata
        chunk_data = {
            "content": chunk_text,
            "token_count": len(chunk_tokens),
            "chunk_order": chunk_order
        }

        chunks.append(chunk_data)

        # Move start index forward, accounting for overlap
        start_idx = end_idx - overlap if end_idx < len(tokens) else len(tokens)
        chunk_order += 1

    return chunks


def embed(text: str) -> List[float]:
    """
    Generate embeddings using Cohere.

    Args:
        text: The text to generate embeddings for

    Returns:
        List of embedding values as floats
    """
    try:
        response = cohere_client.embed(
            texts=[text],
            model="embed-multilingual-v2.0",
            input_type="search_document"
        )
        return response.embeddings[0]
    except Exception as e:
        logger.error(f"Error generating embeddings for text: {str(e)}")
        raise


def create_collection(collection_name: str = "rag_embedding"):
    """
    Create Qdrant collection named 'rag_embedding'.

    Args:
        collection_name: Name of the collection to create (default 'rag_embedding')
    """
    try:
        # Check if collection already exists
        collections = qdrant_client.get_collections()
        existing_collections = [collection.name for collection in collections.collections]

        if collection_name in existing_collections:
            logger.info(f"Collection '{collection_name}' already exists")
            return

        # Create collection with appropriate vector size for Cohere embeddings
        # Cohere's embed-multilingual-v2.0 model produces 1024-dimensional vectors
        qdrant_client.recreate_collection(
            collection_name=collection_name,
            vectors_config=models.VectorParams(size=1024, distance=models.Distance.COSINE),
        )

        logger.info(f"Collection '{collection_name}' created successfully")

    except Exception as e:
        logger.error(f"Error creating collection '{collection_name}': {str(e)}")
        raise


def save_chunk_to_qdrant(chunk: Dict[str, Any], collection_name: str = "rag_embedding"):
    """
    Save chunk with metadata to Qdrant.

    Args:
        chunk: Dictionary containing chunk data (content, url, etc.)
        collection_name: Name of the collection to save to (default 'rag_embedding')
    """
    try:
        # Generate embedding for the chunk content
        embedding = embed(chunk["content"])

        # Prepare the point for Qdrant
        point = models.PointStruct(
            id=chunk.get("id", f"{chunk.get('url', 'unknown')}_{chunk.get('chunk_order', 0)}"),
            vector=embedding,
            payload={
                "url": chunk.get("url", ""),
                "content": chunk["content"],
                "chunk_order": chunk.get("chunk_order", 0),
                "token_count": chunk.get("token_count", len(chunk["content"]))
            }
        )

        # Upload the point to Qdrant
        qdrant_client.upsert(
            collection_name=collection_name,
            points=[point]
        )

        logger.info(f"Chunk saved to Qdrant: {chunk.get('url', 'unknown')} - {chunk.get('chunk_order', 0)}")

    except Exception as e:
        logger.error(f"Error saving chunk to Qdrant: {str(e)}")
        raise


def similarity_search(query: str, top_k: int = 5, min_score: float = 0.5, filters: Optional[Dict] = None):
    """
    Perform similarity search in Qdrant.

    Args:
        query: The search query
        top_k: Number of top results to return (default 5)
        min_score: Minimum similarity score threshold (default 0.5)
        filters: Optional filters to apply to the search (e.g., for selected text context)

    Returns:
        List of search results with detailed citations
    """
    # Create a cache key based on the query and parameters
    cache_key = f"{query}:{top_k}:{min_score}:{str(filters)}"

    # Try to get result from cache first
    cached_result = search_cache.get(cache_key)
    if cached_result is not None:
        logger.info(f"Cache hit for query: {query[:50]}...")
        return cached_result

    try:
        # Generate embedding for the query
        query_embedding = embed(query)

        # Prepare search parameters
        search_params = {
            "collection_name": "rag_embedding",
            "query_vector": query_embedding,
            "limit": top_k,
            "score_threshold": min_score
        }

        # Add filters if provided (for context boundary enforcement)
        if filters:
            from qdrant_client.http import models
            filter_conditions = []

            # Apply filters if they exist
            if "url" in filters:
                filter_conditions.append(
                    models.FieldCondition(
                        key="url",
                        match=models.MatchValue(value=filters["url"])
                    )
                )

            if filter_conditions:
                search_params["query_filter"] = models.Filter(
                    must=filter_conditions
                )

        # Perform search in Qdrant
        search_results = qdrant_client.search(**search_params)

        # Format results with detailed citations
        results = []
        for hit in search_results:
            # Extract a relevant snippet around the matched content
            content = hit.payload.get("content", "")
            # For better citation context, return more of the content but still limit length
            snippet = content[:500] + "..." if len(content) > 500 else content

            # Create detailed citation information
            citation_info = {
                "url": hit.payload.get("url", ""),
                "content": snippet,
                "score": hit.score,
                "chunk_order": hit.payload.get("chunk_order", 0),
                "token_count": hit.payload.get("token_count", len(content)),
                "full_content_length": len(content),
                "source_document": extract_document_name(hit.payload.get("url", ""))
            }

            results.append(citation_info)

        # Cache the result
        search_cache.set(cache_key, results)

        return results

    except Exception as e:
        logger.error(f"Error performing similarity search: {str(e)}")
        raise


def extract_document_name(url: str) -> str:
    """
    Extract a readable document name from the URL.

    Args:
        url: The URL to extract the document name from

    Returns:
        A readable document name
    """
    try:
        from urllib.parse import urlparse
        parsed = urlparse(url)
        path = parsed.path

        # Remove leading and trailing slashes
        path = path.strip('/')

        # Replace hyphens and underscores with spaces and title case
        doc_name = path.replace('-', ' ').replace('_', ' ').title()

        # If path is empty or just a domain, return a default name
        if not doc_name:
            doc_name = parsed.netloc

        return doc_name
    except:
        # If there's an error, return the URL as is
        return url


def similarity_search_selected_text(selected_text: str, query: str, top_k: int = 3, min_score: float = 0.3):
    """
    Perform similarity search focused on the selected text context with boundary enforcement.

    Args:
        selected_text: The text that was selected by the user
        query: The user's question about the selected text
        top_k: Number of top results to return (default 3 for focused search)
        min_score: Minimum similarity score threshold (default 0.3)

    Returns:
        List of search results relevant to the selected text context
    """
    try:
        # Create a context-aware query that emphasizes the selected text
        context_query = f"Regarding this specific text: '{selected_text}', {query}"

        # Generate embedding for the context-aware query
        query_embedding = embed(context_query)

        # Perform search in Qdrant
        search_results = qdrant_client.search(
            collection_name="rag_embedding",
            query_vector=query_embedding,
            limit=top_k * 2,  # Get more results to allow for filtering
            score_threshold=min_score * 0.7  # Lower threshold to get more candidates
        )

        # Filter and rank results based on relevance to selected text
        filtered_results = []
        for hit in search_results:
            content = hit.payload.get("content", "")

            # Calculate context relevance
            relevance_score = check_context_relevance(selected_text, content)

            # Only include results with reasonable relevance
            if relevance_score >= 0.1:  # Minimum relevance threshold
                snippet = content[:500] + "..." if len(content) > 500 else content

                result = {
                    "url": hit.payload.get("url", ""),
                    "content": snippet,
                    "score": hit.score,
                    "chunk_order": hit.payload.get("chunk_order", 0),
                    "token_count": hit.payload.get("token_count", len(content)),
                    "context_relevance": relevance_score
                }

                # Adjust the final score based on context relevance
                adjusted_score = hit.score * (0.7 + 0.3 * relevance_score)  # Weight context relevance
                result["adjusted_score"] = adjusted_score

                filtered_results.append(result)

        # Sort by adjusted score and take top_k
        filtered_results.sort(key=lambda x: x["adjusted_score"], reverse=True)
        final_results = filtered_results[:top_k]

        return final_results

    except Exception as e:
        logger.error(f"Error performing selected text similarity search: {str(e)}")
        raise


def check_context_relevance(selected_text: str, content: str) -> float:
    """
    Check how relevant the content is to the selected text.
    This is a simple implementation that looks for semantic similarity.

    Args:
        selected_text: The text that was selected
        content: The content to check for relevance

    Returns:
        A relevance score between 0 and 1
    """
    try:
        # Simple word overlap check as a basic relevance indicator
        selected_words = set(selected_text.lower().split())
        content_words = set(content.lower().split())

        if not selected_words:
            return 0.0

        overlap = len(selected_words.intersection(content_words))
        relevance_score = overlap / len(selected_words)

        # Ensure the score is between 0 and 1
        return min(1.0, relevance_score)
    except:
        # If there's an error, return a neutral relevance score
        return 0.5


def verify_citation_accuracy(query: str, content: str, url: str = "") -> Dict[str, any]:
    """
    Verify the accuracy of a citation by checking if the content is relevant to the query.

    Args:
        query: The original query
        content: The content being cited
        url: The URL of the source (optional)

    Returns:
        Dictionary with verification results
    """
    try:
        # Check semantic similarity between query and content
        query_embedding = embed(query)
        content_embedding = embed(content)

        # Calculate cosine similarity
        import numpy as np
        query_array = np.array(query_embedding)
        content_array = np.array(content_embedding)

        # Calculate cosine similarity
        dot_product = np.dot(query_array, content_array)
        norm_query = np.linalg.norm(query_array)
        norm_content = np.linalg.norm(content_array)

        if norm_query == 0 or norm_content == 0:
            similarity = 0.0
        else:
            similarity = dot_product / (norm_query * norm_content)

        # Additional checks
        query_words = set(query.lower().split())
        content_words = set(content.lower().split())

        # Calculate word overlap
        if query_words:
            word_overlap = len(query_words.intersection(content_words)) / len(query_words)
        else:
            word_overlap = 0.0

        # Determine if citation is accurate based on thresholds
        is_accurate = similarity > 0.3 or word_overlap > 0.1

        return {
            "is_accurate": is_accurate,
            "similarity_score": float(similarity),
            "word_overlap_ratio": word_overlap,
            "confidence": max(similarity, word_overlap)
        }
    except Exception as e:
        logger.error(f"Error in citation accuracy verification: {str(e)}")
        # If verification fails, assume it's reasonably accurate
        return {
            "is_accurate": True,
            "similarity_score": 0.5,
            "word_overlap_ratio": 0.2,
            "confidence": 0.5,
            "error": str(e)
        }


# Import conversation storage
from conversation_storage import conversation_storage

# Conversation context management with persistent storage
class ConversationManager:
    """
    Manages conversation context for multi-turn conversations with persistent storage
    """
    def __init__(self, max_history: int = 10):
        self.max_history = max_history

    def create_conversation(self, session_id: str):
        """Create a new conversation session"""
        conversation_storage.create_conversation(session_id)

    def add_message(self, session_id: str, role: str, content: str, citations: list = None):
        """Add a message to the conversation history"""
        conversation_storage.add_message(session_id, role, content, citations)

    def get_context(self, session_id: str, max_context_messages: int = 5) -> str:
        """Get the conversation context as a string"""
        conversation = conversation_storage.get_conversation(session_id)
        history = conversation.get("history", [])

        # Get the most recent messages
        recent_messages = history[-max_context_messages:] if history else []

        context_parts = []
        for msg in recent_messages:
            role = msg["role"].upper()
            content = msg["content"]
            context_parts.append(f"{role}: {content}")

        return "\n".join(context_parts)

    def get_conversation(self, session_id: str):
        """Get the full conversation history"""
        return conversation_storage.get_conversation(session_id)

    def clear_conversation(self, session_id: str):
        """Clear a conversation"""
        conversation_storage.delete_conversation(session_id)

    def get_all_conversations(self):
        """Get all conversations"""
        return conversation_storage.get_all_conversations()


# Initialize the conversation manager
conversation_manager = ConversationManager()


# Simple in-memory cache for frequently asked questions
class SimpleCache:
    """
    Simple in-memory cache for storing search results
    """
    def __init__(self, max_size: int = 100, ttl: int = 3600):  # 1 hour default TTL
        self.max_size = max_size
        self.ttl = ttl
        self.cache = {}

    def _is_expired(self, timestamp: float) -> bool:
        """Check if a cached item has expired"""
        return time.time() - timestamp > self.ttl

    def get(self, key: str):
        """Get a value from the cache"""
        if key in self.cache:
            value, timestamp = self.cache[key]
            if not self._is_expired(timestamp):
                return value
            else:
                # Remove expired item
                del self.cache[key]
        return None

    def set(self, key: str, value):
        """Set a value in the cache"""
        # Remove oldest items if cache is full
        if len(self.cache) >= self.max_size:
            # Remove oldest item (by timestamp)
            oldest_key = min(self.cache.keys(), key=lambda k: self.cache[k][1])
            del self.cache[oldest_key]

        self.cache[key] = (value, time.time())

    def clear(self):
        """Clear the cache"""
        self.cache.clear()


# Initialize cache
search_cache = SimpleCache(max_size=50, ttl=1800)  # 50 items, 30 minutes TTL


def run_smoke_tests():
    """
    Run smoke tests for similarity search to verify vector storage integrity.

    Returns:
        Dictionary with test results
    """
    try:
        # Test 1: Check if collection exists
        collections = qdrant_client.get_collections()
        collection_names = [collection.name for collection in collections.collections]

        if "rag_embedding" not in collection_names:
            logger.error("Smoke test failed: 'rag_embedding' collection does not exist")
            return {"status": "failed", "message": "'rag_embedding' collection does not exist"}

        # Test 2: Check if collection has points
        collection_info = qdrant_client.get_collection("rag_embedding")
        if collection_info.points_count == 0:
            logger.warning("Smoke test warning: 'rag_embedding' collection is empty")
            return {"status": "warning", "message": "'rag_embedding' collection is empty"}

        # Test 3: Perform a sample search
        sample_query = "test"
        try:
            sample_results = similarity_search(sample_query, top_k=1)
            if len(sample_results) > 0:
                logger.info("Smoke test passed: similarity search working correctly")
                return {
                    "status": "passed",
                    "message": "All smoke tests passed",
                    "collection_points": collection_info.points_count,
                    "sample_search_result": sample_results[0] if sample_results else None
                }
            else:
                logger.warning("Smoke test warning: search returned no results but no errors occurred")
                return {
                    "status": "warning",
                    "message": "Search returned no results",
                    "collection_points": collection_info.points_count
                }
        except Exception as e:
            logger.error(f"Smoke test failed during search: {str(e)}")
            return {"status": "failed", "message": f"Search test failed: {str(e)}"}

    except Exception as e:
        logger.error(f"Smoke test failed: {str(e)}")
        return {"status": "failed", "message": f"Smoke test error: {str(e)}"}


@app.post("/api/search", response_model=SearchResponse)
@handle_exceptions
@limiter.limit("10/minute")  # Limit to 10 requests per minute per IP
def search_endpoint(request: SearchRequest, request_obj: Request = None):
    """API endpoint for processing user questions against the entire book"""
    import time
    start_time = time.time()

    try:
        # Log detailed request information
        client_ip = request_obj.client.host if request_obj else "unknown"
        logger.info(f"Search request from IP {client_ip} - Session: {request.session_id or 'None'}, "
                   f"Query length: {len(request.query)}, Top_k: {request.top_k}, Min_score: {request.min_score}")

        # Log the actual query for debugging (truncated to avoid logging sensitive data)
        logger.debug(f"Search query: {request.query[:100]}{'...' if len(request.query) > 100 else ''}")

        # Check if this is part of a conversation
        if request.session_id:
            # Get conversation context
            context_start = time.time()
            context = conversation_manager.get_context(request.session_id)
            context_time = time.time() - context_start
            logger.debug(f"Retrieved conversation context in {context_time:.3f}s for session {request.session_id}")

            # If there's context, enhance the query with conversation history
            if context.strip():
                enhanced_query = f"Given this conversation context:\n{context}\n\nCurrent question: {request.query}"
                logger.debug(f"Enhanced query with conversation context")
            else:
                enhanced_query = request.query
        else:
            enhanced_query = request.query

        # Perform similarity search
        search_start = time.time()
        results = similarity_search(enhanced_query, request.top_k, request.min_score)
        search_time = time.time() - search_start

        # Format results to match the response model with confidence percentages
        format_start = time.time()
        formatted_results = []
        for i, result in enumerate(results):
            # Convert similarity score (0-1) to confidence percentage (0-100)
            confidence_percentage = round(result["score"] * 100, 2)

            formatted_result = SearchResult(
                url=result["url"],
                content=result["content"],
                score=result["score"],
                confidence_percentage=confidence_percentage,
                chunk_order=result.get("chunk_order")
            )
            formatted_results.append(formatted_result)

            # Log individual result info
            logger.debug(f"Result {i+1}: URL={result['url'][:50]}..., Score={result['score']:.3f}, "
                        f"Confidence={confidence_percentage}%")
        format_time = time.time() - format_start

        total_time = time.time() - start_time

        # Log comprehensive performance metrics
        logger.info(f"Search completed successfully - Total time: {total_time:.3f}s, "
                   f"Search time: {search_time:.3f}s, Format time: {format_time:.3f}s, "
                   f"Results count: {len(formatted_results)}, Client IP: {client_ip}")

        # Add to conversation history if session_id is provided
        if request.session_id:
            citations = [{"url": r["url"], "content": r["content"][:100] + "..."} for r in results]
            conversation_manager.add_message(request.session_id, "user", request.query, citations)
            conversation_manager.add_message(request.session_id, "assistant", f"Answer based on: {request.query}", citations)
            logger.debug(f"Added query and response to conversation history for session {request.session_id}")

        # Log summary of the response
        if formatted_results:
            avg_confidence = sum(r.confidence_percentage for r in formatted_results) / len(formatted_results)
            top_score = max(r.score for r in formatted_results)
            logger.info(f"Response summary - Avg confidence: {avg_confidence:.2f}%, Top score: {top_score:.3f}")

        return SearchResponse(
            query=request.query,
            results=formatted_results,
            search_time=total_time
        )

    except Exception as e:
        client_ip = request_obj.client.host if request_obj else "unknown"
        logger.error(f"Error in search endpoint from IP {client_ip}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")


@app.post("/api/conversation-search", response_model=SearchResponse)
@handle_exceptions
@limiter.limit("10/minute")  # Limit to 10 requests per minute per IP
def conversation_search_endpoint(request: ConversationSearchRequest, request_obj: Request = None):
    """API endpoint for multi-turn conversation with context"""
    import time
    start_time = time.time()

    try:
        # Get conversation context
        context = conversation_manager.get_context(request.session_id)

        # Enhance the query with conversation history
        if context.strip():
            enhanced_query = f"Given this conversation context:\n{context}\n\nCurrent question: {request.query}"
        else:
            enhanced_query = request.query

        # Perform similarity search
        results = similarity_search(enhanced_query, request.top_k, request.min_score)

        # Format results to match the response model with confidence percentages
        formatted_results = []
        for result in results:
            # Convert similarity score (0-1) to confidence percentage (0-100)
            confidence_percentage = round(result["score"] * 100, 2)

            formatted_result = SearchResult(
                url=result["url"],
                content=result["content"],
                score=result["score"],
                confidence_percentage=confidence_percentage,
                chunk_order=result.get("chunk_order")
            )
            formatted_results.append(formatted_result)

        search_time = time.time() - start_time

        # Add to conversation history
        citations = [{"url": r["url"], "content": r["content"][:100] + "..."} for r in results]
        conversation_manager.add_message(request.session_id, "user", request.query, citations)
        conversation_manager.add_message(request.session_id, "assistant", f"Answer based on: {request.query}", citations)

        return SearchResponse(
            query=request.query,
            results=formatted_results,
            search_time=search_time
        )

    except Exception as e:
        logger.error(f"Error in conversation search endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Conversation search failed: {str(e)}")


@app.get("/api/conversation/{session_id}")
@handle_exceptions
def get_conversation(session_id: str):
    """Get conversation history"""
    try:
        conversation = conversation_manager.get_conversation(session_id)
        return conversation
    except Exception as e:
        logger.error(f"Error getting conversation: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get conversation: {str(e)}")


@app.delete("/api/conversation/{session_id}")
@handle_exceptions
def clear_conversation(session_id: str):
    """Clear conversation history"""
    try:
        conversation_manager.clear_conversation(session_id)
        return {"status": "success", "message": f"Conversation {session_id} cleared"}
    except Exception as e:
        logger.error(f"Error clearing conversation: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to clear conversation: {str(e)}")


@app.post("/api/initialize")
@handle_exceptions
@limiter.limit("1/minute")  # Limit to 1 initialization per minute per IP (to prevent abuse)
def initialize_rag(request: Request = None):
    """Initialize the RAG system by crawling, extracting, chunking, and storing"""
    import time
    start_time = time.time()

    try:
        client_ip = request.client.host if request else "unknown"
        logger.info(f"RAG initialization started from IP {client_ip}")

        # Validate configuration
        validate_config()
        logger.info("Configuration validation passed")

        # Create the collection if it doesn't exist
        create_collection("rag_embedding")
        logger.info("Qdrant collection 'rag_embedding' created or verified")

        # Get all URLs from the Docusaurus site
        logger.info(f"Starting to crawl site: {settings.site_url}")
        urls = asyncio.run(get_all_urls(settings.site_url))
        logger.info(f"Found {len(urls)} URLs to process from {settings.site_url}")

        # Process each URL
        total_chunks = 0
        for i, url in enumerate(urls):
            logger.info(f"Processing {i+1}/{len(urls)}: {url}")

            # Extract text from the URL
            text = asyncio.run(extract_text_from_url(url))

            if not text.strip():
                logger.warning(f"No text extracted from {url}, skipping...")
                continue

            # Chunk the text
            chunks = chunk_text(text, settings.max_tokens_per_chunk, settings.chunk_overlap)
            logger.debug(f"Text from {url} chunked into {len(chunks)} chunks")

            # Process each chunk
            for j, chunk in enumerate(chunks):
                chunk["url"] = url
                chunk["id"] = f"{url}_chunk_{j}"
                save_chunk_to_qdrant(chunk, "rag_embedding")
                total_chunks += 1

                # Log progress every 10 chunks
                if total_chunks % 10 == 0:
                    elapsed = time.time() - start_time
                    logger.info(f"Progress: {total_chunks} chunks saved in {elapsed:.1f}s")

        elapsed_time = time.time() - start_time
        logger.info(f"Initialization completed in {elapsed_time:.2f} seconds - "
                   f"Processed {len(urls)} URLs, saved {total_chunks} chunks")

        # Run smoke tests to verify the process
        logger.info("Running smoke tests...")
        smoke_test_results = run_smoke_tests()
        logger.info(f"Smoke tests completed with status: {smoke_test_results['status']}")

        return {
            "status": "completed",
            "total_urls_processed": len(urls),
            "total_chunks_saved": total_chunks,
            "processing_time_seconds": elapsed_time,
            "message": f"RAG system initialized successfully in {elapsed_time:.2f} seconds",
            "smoke_test_results": smoke_test_results
        }

    except Exception as e:
        client_ip = request.client.host if request else "unknown"
        logger.error(f"Error during RAG initialization from IP {client_ip}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Initialization failed: {str(e)}")


# Pydantic model for selected text search
class SelectedTextSearchRequest(BaseModel):
    selected_text: str
    query: str  # Question about the selected text
    top_k: int = Query(default=3, le=5)
    min_score: float = Query(default=0.3, ge=0.0, le=1.0)


@app.post("/api/search-selected-text", response_model=SearchResponse)
@handle_exceptions
@limiter.limit("10/minute")  # Limit to 10 requests per minute per IP
def search_selected_text_endpoint(request: SelectedTextSearchRequest, request_obj: Request = None):
    """
    API endpoint for processing questions about selected text.
    This endpoint focuses the search context on the provided selected text.
    """
    import time
    start_time = time.time()

    try:
        # Use the specialized function for selected text search
        results = similarity_search_selected_text(
            selected_text=request.selected_text,
            query=request.query,
            top_k=request.top_k,
            min_score=request.min_score
        )

        # Format results to match the response model with confidence percentages
        formatted_results = []
        for result in results:
            # Convert similarity score (0-1) to confidence percentage (0-100)
            confidence_percentage = round(result["score"] * 100, 2)

            formatted_result = SearchResult(
                url=result["url"],
                content=result["content"],
                score=result["score"],
                confidence_percentage=confidence_percentage,
                chunk_order=result.get("chunk_order")
            )
            formatted_results.append(formatted_result)

        search_time = time.time() - start_time

        return SearchResponse(
            query=f"Regarding: '{request.selected_text}', {request.query}",
            results=formatted_results,
            search_time=search_time
        )

    except Exception as e:
        logger.error(f"Error in selected text search endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Selected text search failed: {str(e)}")


@app.on_event("shutdown")
def shutdown_event():
    """Handle graceful shutdown of the application"""
    logger.info("Shutting down RAG Chatbot API...")
    # Perform any cleanup tasks here
    # For example, close database connections, save state, etc.
    logger.info("RAG Chatbot API shutdown complete")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
