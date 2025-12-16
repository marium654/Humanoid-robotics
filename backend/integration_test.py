#!/usr/bin/env python3
"""
Integration test script for RAG Chatbot with Docusaurus site.
This script outlines the steps for performing final integration testing.
"""

import requests
import time
import sys
import os
from urllib.parse import urljoin

def test_integration(site_url="https://vercel.com/marium-anwars-projects/humanoid-robotics", api_url="http://localhost:8000"):
    """
    Perform integration tests between the RAG chatbot and the Docusaurus site.
    """
    print(f"Starting integration tests...")
    print(f"Docusaurus site: {site_url}")
    print(f"RAG API: {api_url}")
    print()

    # Test 1: Check if the API is running
    print("Test 1: Checking if RAG API is running...")
    try:
        response = requests.get(f"{api_url}/health")
        if response.status_code == 200 and response.json().get("status") == "healthy":
            print("✅ API health check passed")
        else:
            print(f"❌ API health check failed: {response.status_code}, {response.text}")
            return False
    except Exception as e:
        print(f"❌ API is not accessible: {e}")
        return False

    # Test 2: Check if Docusaurus site is accessible
    print("\nTest 2: Checking if Docusaurus site is accessible...")
    try:
        response = requests.get(site_url)
        if response.status_code == 200:
            print("✅ Docusaurus site is accessible")
        else:
            print(f"❌ Docusaurus site returned status code: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Docusaurus site is not accessible: {e}")
        return False

    # Test 3: Initialize the RAG system (this should crawl the site)
    print("\nTest 3: Initializing RAG system (this may take several minutes)...")
    try:
        response = requests.post(f"{api_url}/api/initialize", timeout=300)  # 5 minute timeout
        if response.status_code == 200:
            result = response.json()
            print(f"✅ RAG system initialized successfully")
            print(f"   URLs processed: {result.get('total_urls_processed', 'unknown')}")
            print(f"   Chunks saved: {result.get('total_chunks_saved', 'unknown')}")
            print(f"   Processing time: {result.get('processing_time_seconds', 'unknown')}s")

            # Check smoke test results
            smoke_results = result.get('smoke_test_results', {})
            if smoke_results.get('status') == 'passed':
                print("✅ Smoke tests after initialization passed")
            else:
                print(f"⚠️ Smoke tests status: {smoke_results.get('status', 'unknown')}")
                print(f"   Message: {smoke_results.get('message', 'No message')}")
        else:
            print(f"❌ RAG initialization failed: {response.status_code}, {response.text}")
            return False
    except Exception as e:
        print(f"❌ RAG initialization failed with error: {e}")
        return False

    # Test 4: Perform a search query
    print("\nTest 4: Testing search functionality...")
    try:
        search_payload = {
            "query": "What is the main topic of this book?",
            "top_k": 3
        }
        response = requests.post(f"{api_url}/api/search", json=search_payload, timeout=30)

        if response.status_code == 200:
            result = response.json()
            print(f"✅ Search completed successfully")
            print(f"   Query: {result['query']}")
            print(f"   Results count: {len(result['results'])}")
            print(f"   Search time: {result['search_time']:.2f}s")

            if len(result['results']) > 0:
                top_result = result['results'][0]
                print(f"   Top result score: {top_result['score']:.3f}")
                print(f"   Top result confidence: {top_result['confidence_percentage']:.1f}%")
            else:
                print("⚠️ No results returned, but search completed successfully")
        else:
            print(f"❌ Search failed: {response.status_code}, {response.text}")
            return False
    except Exception as e:
        print(f"❌ Search test failed with error: {e}")
        return False

    # Test 5: Test conversation functionality
    print("\nTest 5: Testing conversation functionality...")
    try:
        session_id = "integration-test-session"

        # First message
        search_payload = {
            "query": "What are the key concepts covered?",
            "session_id": session_id,
            "top_k": 2
        }
        response = requests.post(f"{api_url}/api/conversation-search", json=search_payload, timeout=30)

        if response.status_code == 200:
            print("✅ Conversation search completed successfully")

            # Follow-up message to test context
            followup_payload = {
                "query": "Can you elaborate on the first concept?",
                "session_id": session_id,
                "top_k": 2
            }
            response = requests.post(f"{api_url}/api/conversation-search", json=followup_payload, timeout=30)

            if response.status_code == 200:
                print("✅ Conversation follow-up completed successfully")
            else:
                print(f"❌ Conversation follow-up failed: {response.status_code}, {response.text}")
                return False
        else:
            print(f"❌ Conversation search failed: {response.status_code}, {response.text}")
            return False
    except Exception as e:
        print(f"❌ Conversation test failed with error: {e}")
        return False

    # Test 6: Test selected text functionality
    print("\nTest 6: Testing selected text functionality...")
    try:
        selected_text_payload = {
            "selected_text": "This is a sample text that represents selected content",
            "query": "What can you tell me about this selected text?",
            "top_k": 2
        }
        response = requests.post(f"{api_url}/api/search-selected-text", json=selected_text_payload, timeout=30)

        if response.status_code == 200:
            print("✅ Selected text search completed successfully")
        else:
            print(f"❌ Selected text search failed: {response.status_code}, {response.text}")
            return False
    except Exception as e:
        print(f"❌ Selected text test failed with error: {e}")
        return False

    print("\n🎉 All integration tests completed successfully!")
    print("\nIntegration testing summary:")
    print("- API health check: PASSED")
    print("- Docusaurus site accessibility: PASSED")
    print("- RAG system initialization: PASSED")
    print("- Search functionality: PASSED")
    print("- Conversation functionality: PASSED")
    print("- Selected text functionality: PASSED")
    print("\nThe RAG Chatbot is fully integrated with the Docusaurus site!")

    return True

if __name__ == "__main__":
    success = test_integration()
    sys.exit(0 if success else 1)