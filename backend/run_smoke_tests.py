#!/usr/bin/env python3
"""
Script to run smoke tests for the RAG Chatbot system.
This verifies vector storage integrity and similarity search functionality.
"""

import sys
import os
# Add the backend directory to the path so we can import main
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from main import run_smoke_tests
from config import validate_config

def main():
    print("Starting RAG Chatbot smoke tests...")

    # Validate configuration first
    try:
        validate_config()
        print("✅ Configuration validation passed")
    except Exception as e:
        print(f"❌ Configuration validation failed: {e}")
        return False

    # Run the smoke tests
    try:
        results = run_smoke_tests()
        print(f" smoke test results:")
        print(f"  Status: {results['status']}")
        print(f"  Message: {results['message']}")

        if results['status'] == 'passed':
            print("✅ All smoke tests passed!")
            return True
        elif results['status'] == 'warning':
            print("⚠️  Smoke tests completed with warnings:")
            print(f"   {results.get('message', 'Unknown warning')}")
            return True  # Consider warnings as acceptable for smoke test purposes
        else:
            print("❌ Smoke tests failed:")
            print(f"   {results.get('message', 'Unknown error')}")
            return False

    except Exception as e:
        print(f"❌ Error running smoke tests: {e}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)