# Quickstart: RAG Pipeline Spec 2: Retrieval Validation & Pipeline Testing

**Feature**: RAG Pipeline Spec 2: Retrieval Validation & Pipeline Testing
**Date**: 2025-12-16

## Overview

This guide provides instructions for setting up and running the RAG retrieval validation system. The system validates that previously stored embeddings in Qdrant can be accurately retrieved using similarity search, ensuring the RAG pipeline functions correctly before agent construction.

## Prerequisites

- Python 3.11 or higher
- pip package manager
- Access to Cohere API (with valid API key)
- Access to Qdrant Cloud (with valid URL and API key)
- Previously generated embeddings from Spec 1 (stored in Qdrant)

## Environment Setup

### 1. Clone the Repository
```bash
git clone <repository-url>
cd <repository-name>
```

### 2. Set up Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

If no requirements.txt exists, install the required packages:
```bash
pip install cohere qdrant-client pytest python-dotenv
```

### 4. Configure Environment Variables
Create a `.env` file in the project root with the following variables:

```env
COHERE_API_KEY=your_cohere_api_key_here
QDRANT_URL=your_qdrant_cloud_url_here
QDRANT_API_KEY=your_qdrant_api_key_here
COLLECTION_NAME=your_collection_name_from_spec1
```

## Running Validation Tests

### 1. Run the Complete Test Suite
```bash
python -m pytest tests/rag_validation_tests/ -v
```

### 2. Run Specific Validation Tests

For accuracy validation:
```bash
python -m pytest tests/rag_validation_tests/test_retrieval_accuracy.py -v
```

For performance validation:
```bash
python -m pytest tests/rag_validation_tests/test_performance.py -v
```

For metadata integrity validation:
```bash
python -m pytest tests/rag_validation_tests/test_metadata_integrity.py -v
```

### 3. Run with Coverage Report
```bash
python -m pytest tests/rag_validation_tests/ --cov=src/rag_validation --cov-report=html
```

## Running Validation Scripts

### 1. Execute All Validation Tests
```bash
python scripts/run_validation_tests.py
```

### 2. Execute Validation with Specific Parameters
```bash
python scripts/run_validation_tests.py --top-k 5 --test-category all
```

Available options:
- `--top-k`: Number of top results to retrieve (default: 5)
- `--test-category`: Category of tests to run (accuracy, performance, metadata, all)
- `--query-limit`: Limit number of queries to test (default: all)

## Custom Test Queries

To add custom test queries, create a JSON file with the following structure:

```json
{
  "test_queries": [
    {
      "id": "test_001",
      "text": "What are the key principles of humanoid robotics?",
      "expected_chunks": ["chunk_001", "chunk_005", "chunk_012"],
      "category": "introduction"
    }
  ]
}
```

Place the file in the `tests/fixtures/` directory and reference it in your tests.

## Understanding Results

### Success Criteria
- Retrieval accuracy: ≥95% of test queries return correct top-k chunks
- Performance: <200ms for single query retrieval
- Metadata integrity: 100% correct URL, chunk index, and text content

### Output Files
- `validation_results.json`: Detailed results of all validation tests
- `metrics_report.txt`: Summary of quality metrics
- `error_log.txt`: Any errors encountered during validation

## Troubleshooting

### Common Issues

1. **Authentication Errors**: Verify your Cohere and Qdrant API keys are correct in the `.env` file.

2. **Connection Issues**: Ensure your Qdrant URL is accessible and the collection from Spec 1 exists.

3. **Performance Failures**: If latency tests fail, check your network connection and Qdrant Cloud performance.

4. **Accuracy Failures**: If accuracy tests fail, verify that the same embeddings from Spec 1 are being used.

### Debug Mode
To run tests in debug mode with additional logging:
```bash
python scripts/run_validation_tests.py --debug
```

## Next Steps

After successful validation:
1. Review the `validation_results.json` and `metrics_report.txt`
2. Confirm all success criteria are met (≥95% accuracy, <200ms latency)
3. Proceed to Spec 3: Agent Construction if validation passes
4. If validation fails, address the issues and re-run tests

## Development

### Adding New Test Cases
1. Add new test queries to the appropriate test file in `tests/rag_validation_tests/`
2. Follow the existing test structure and parameterization patterns
3. Run tests to verify new cases work correctly

### Extending Validation
1. Create new test files in `tests/rag_validation_tests/` for additional validation types
2. Follow the same patterns as existing tests
3. Update the main validation script to include new test categories