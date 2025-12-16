"""
End-to-end test script for RAG Chatbot functionality
"""

import asyncio
import os
import sys
from pathlib import Path

# Add the backend directory to the path so we can import our modules
sys.path.insert(0, str(Path(__file__).parent))

from main import get_all_urls, extract_text_from_url, chunk_text, embed, create_collection, save_chunk_to_qdrant, similarity_search, run_smoke_tests
from config import settings, validate_config


async def test_end_to_end():
    """Test end-to-end functionality with sample operations"""
    print("Starting end-to-end tests for RAG Chatbot...")

    try:
        # 1. Validate configuration
        print("\n1. Validating configuration...")
        validate_config()
        print("✓ Configuration validated")

        # 2. Test collection creation
        print("\n2. Testing collection creation...")
        create_collection("rag_embedding")
        print("✓ Collection created/retrieved successfully")

        # 3. Test URL crawling (using a sample URL from the site)
        print("\n3. Testing URL crawling...")
        sample_urls = await get_all_urls(settings.site_url)
        print(f"✓ Found {len(sample_urls)} URLs from the site")

        if sample_urls:
            # 4. Test text extraction from the first URL
            print(f"\n4. Testing text extraction from: {sample_urls[0][:50]}...")
            sample_text = await extract_text_from_url(sample_urls[0])
            print(f"✓ Extracted {len(sample_text)} characters of text")

            # 5. Test text chunking
            print(f"\n5. Testing text chunking...")
            chunks = chunk_text(sample_text[:5000])  # Use first 5000 chars to avoid very long processing
            print(f"✓ Text chunked into {len(chunks)} chunks")

            # 6. Test embedding generation (first chunk only for efficiency)
            if chunks:
                print(f"\n6. Testing embedding generation...")
                sample_chunk = chunks[0]["content"]
                embedding = embed(sample_chunk)
                print(f"✓ Generated embedding with {len(embedding)} dimensions")

                # 7. Test saving to Qdrant
                print(f"\n7. Testing saving to Qdrant...")
                chunk_data = {
                    "content": sample_chunk,
                    "url": sample_urls[0],
                    "chunk_order": 0,
                    "token_count": len(sample_chunk)
                }
                save_chunk_to_qdrant(chunk_data)
                print("✓ Chunk saved to Qdrant")

        # 8. Test similarity search
        print(f"\n8. Testing similarity search...")
        sample_query = "What is this book about?"
        search_results = similarity_search(sample_query, top_k=2)
        print(f"✓ Search completed, found {len(search_results)} results")

        # 9. Run smoke tests
        print(f"\n9. Running smoke tests...")
        smoke_results = run_smoke_tests()
        print(f"✓ Smoke tests completed: {smoke_results['status']}")
        print(f"  Message: {smoke_results['message']}")

        print("\n✓ All end-to-end tests completed successfully!")
        return True

    except Exception as e:
        print(f"\n✗ End-to-end test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = asyncio.run(test_end_to_end())
    if success:
        print("\n🎉 All tests passed!")
        sys.exit(0)
    else:
        print("\n❌ Some tests failed!")
        sys.exit(1)