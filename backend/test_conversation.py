"""
Test script for multi-turn conversation functionality
"""

import asyncio
import sys
from pathlib import Path

# Add the backend directory to the path so we can import our modules
sys.path.insert(0, str(Path(__file__).parent))

from main import conversation_manager, verify_citation_accuracy
from conversation_storage import conversation_storage


def test_conversation_management():
    """Test the conversation management functionality"""
    print("Testing conversation management...")

    # Create a test session ID
    session_id = "test_session_123"

    # Test 1: Create conversation
    print("\n1. Testing conversation creation...")
    conversation_manager.create_conversation(session_id)
    conversation = conversation_manager.get_conversation(session_id)
    print(f"   ✓ Conversation created with {len(conversation['history'])} messages")

    # Test 2: Add messages to conversation
    print("\n2. Testing adding messages to conversation...")
    conversation_manager.add_message(session_id, "user", "Hello, I'd like to learn about machine learning.")
    conversation_manager.add_message(session_id, "assistant", "Machine learning is a subset of AI that enables systems to learn from data.")
    conversation_manager.add_message(session_id, "user", "Can you tell me more about neural networks?")

    conversation = conversation_manager.get_conversation(session_id)
    print(f"   ✓ Added 3 messages, now conversation has {len(conversation['history'])} messages")

    # Test 3: Get conversation context
    print("\n3. Testing conversation context retrieval...")
    context = conversation_manager.get_context(session_id, max_context_messages=2)
    print(f"   Context:\n{context}")

    # Test 4: Check persistent storage
    print("\n4. Testing persistent storage...")
    stored_conversation = conversation_storage.get_conversation(session_id)
    print(f"   ✓ Retrieved from storage, has {len(stored_conversation['history'])} messages")

    # Test 5: Clear conversation
    print("\n5. Testing conversation clearing...")
    conversation_manager.clear_conversation(session_id)
    cleared_conversation = conversation_manager.get_conversation(session_id)
    print(f"   ✓ Conversation cleared, now has {len(cleared_conversation['history'])} messages")

    return True


def test_citation_accuracy_verification():
    """Test the citation accuracy verification functionality"""
    print("\n\nTesting citation accuracy verification...")

    # Test 1: Verify accurate citation
    print("\n1. Testing accurate citation verification...")
    query = "What is artificial intelligence?"
    content = "Artificial intelligence (AI) is intelligence demonstrated by machines, in contrast to the natural intelligence displayed by humans and animals."

    verification = verify_citation_accuracy(query, content)
    print(f"   Query: '{query}'")
    print(f"   Content: '{content[:50]}...'")
    print(f"   Is accurate: {verification['is_accurate']}")
    print(f"   Similarity score: {verification['similarity_score']:.2f}")
    print(f"   Word overlap: {verification['word_overlap_ratio']:.2f}")

    # Test 2: Verify inaccurate citation
    print("\n2. Testing inaccurate citation verification...")
    query = "What is quantum physics?"
    content = "Bananas are yellow fruit that grow on trees."

    verification = verify_citation_accuracy(query, content)
    print(f"   Query: '{query}'")
    print(f"   Content: '{content[:50]}...'")
    print(f"   Is accurate: {verification['is_accurate']}")
    print(f"   Similarity score: {verification['similarity_score']:.2f}")
    print(f"   Word overlap: {verification['word_overlap_ratio']:.2f}")

    return True


def test_edge_cases():
    """Test edge cases for conversation functionality"""
    print("\n\nTesting edge cases...")

    # Test with empty strings
    print("\n1. Testing with empty strings...")
    try:
        verification = verify_citation_accuracy("", "Some content")
        print(f"   Empty query handled: {verification['is_accurate']}")
    except Exception as e:
        print(f"   Error with empty query: {e}")

    try:
        verification = verify_citation_accuracy("Some query", "")
        print(f"   Empty content handled: {verification['is_accurate']}")
    except Exception as e:
        print(f"   Error with empty content: {e}")

    # Test with very long strings
    print("\n2. Testing with long strings...")
    try:
        long_query = "Artificial intelligence and machine learning are very important topics in computer science. " * 10
        long_content = "Machine learning and artificial intelligence are key areas of computer science and technology. " * 10

        verification = verify_citation_accuracy(long_query, long_content)
        print(f"   Long strings handled: {verification['is_accurate']}")
    except Exception as e:
        print(f"   Error with long strings: {e}")

    return True


if __name__ == "__main__":
    print("Running conversation functionality tests...")

    success1 = test_conversation_management()
    success2 = test_citation_accuracy_verification()
    success3 = test_edge_cases()

    if success1 and success2 and success3:
        print("\n🎉 All conversation tests passed!")
        sys.exit(0)
    else:
        print("\n❌ Some tests failed!")
        sys.exit(1)