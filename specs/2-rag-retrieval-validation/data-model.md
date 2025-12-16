# Data Model: RAG Pipeline Spec 2: Retrieval Validation & Pipeline Testing

**Feature**: RAG Pipeline Spec 2: Retrieval Validation & Pipeline Testing
**Date**: 2025-12-16

## Overview

This document defines the data models used in the RAG retrieval validation system. These models represent the entities identified in the feature specification and support the functional requirements for validation.

## Core Entities

### Query
**Description**: A text input representing a user question or search request that needs to be matched against document chunks
**Fields**:
- `id`: Unique identifier for the test query
- `text`: The actual query text content
- `expected_chunks`: List of expected relevant chunk IDs that should be retrieved
- `category`: The topic/category of the query (e.g., chapter-specific)
- `created_at`: Timestamp when the query was created

**Validation Rules**:
- Text must not be empty
- Expected chunks must reference valid document chunks
- ID must be unique across all test queries

### Document Chunk
**Description**: A segment of text from the book that has been processed and stored in the vector database
**Fields**:
- `chunk_id`: Unique identifier for the chunk
- `text_content`: The actual text content of the chunk
- `url`: Source URL where the content originated
- `chunk_index`: Position index of the chunk within the source document
- `embedding_vector`: The vector representation of the text content
- `metadata`: Additional metadata associated with the chunk

**Validation Rules**:
- Text content must not be empty
- URL must be a valid format
- Chunk index must be a non-negative integer
- Embedding vector must have consistent dimensions

### Retrieval Result
**Description**: A ranked list of document chunks with associated metadata that match the input query
**Fields**:
- `query_id`: Reference to the original query
- `retrieved_chunks`: List of retrieved document chunks in ranked order
- `scores`: Similarity scores for each retrieved chunk
- `retrieval_time_ms`: Time taken to perform the retrieval in milliseconds
- `timestamp`: When the retrieval was performed
- `accuracy_metrics`: Metrics about the retrieval quality

**Validation Rules**:
- Query ID must reference a valid query
- Retrieved chunks must be ranked by similarity score (descending)
- Retrieval time must be a positive number
- Accuracy metrics must include precision and recall calculations

### Validation Test Case
**Description**: A predefined query with expected retrieval results used to validate system accuracy
**Fields**:
- `test_case_id`: Unique identifier for the test case
- `query`: The input query for the test
- `expected_top_k`: The number of top results expected
- `expected_chunks`: List of expected chunk IDs in order of relevance
- `test_category`: Category of the test (accuracy, performance, metadata)
- `pass_threshold`: Minimum threshold for the test to pass

**Validation Rules**:
- Test case ID must be unique
- Expected chunks must reference valid document chunks
- Pass threshold must be between 0 and 1 for accuracy tests
- Expected top-k must be a positive integer

### Quality Metric
**Description**: Measurable data about the retrieval quality and system performance
**Fields**:
- `metric_id`: Unique identifier for the metric
- `metric_type`: Type of metric (accuracy, latency, metadata_integrity)
- `value`: The measured value
- `threshold`: The required threshold for passing
- `timestamp`: When the metric was recorded
- `context`: Additional context about how the metric was measured

**Validation Rules**:
- Metric type must be one of the predefined types
- Value and threshold must be appropriate for the metric type
- Timestamp must be in the past or present

### Error Log Entry
**Description**: Record of errors encountered during validation process
**Fields**:
- `log_id`: Unique identifier for the log entry
- `error_type`: Type of error (missing_vector, malformed_metadata, low_quality_match)
- `description`: Detailed description of the error
- `timestamp`: When the error occurred
- `query_id`: Reference to the query that caused the error (if applicable)
- `chunk_id`: Reference to the chunk involved in the error (if applicable)

**Validation Rules**:
- Error type must be one of the predefined types
- Description must not be empty
- Timestamp must be in the past or present

## Relationships

- A `Query` can have multiple `Validation Test Case` entries associated with it
- A `Validation Test Case` references one `Query` and expects multiple `Document Chunk` results
- A `Retrieval Result` is generated from one `Query` and contains multiple `Document Chunk` references
- Multiple `Quality Metric` entries can be generated from a single `Retrieval Result`
- Multiple `Error Log Entry` entries can be associated with a `Query` or `Document Chunk`

## State Transitions

### Validation Test Case
- `DRAFT` → `ACTIVE`: When the test case is ready for execution
- `ACTIVE` → `ARCHIVED`: When the test case is no longer needed

### Retrieval Result
- `PROCESSING` → `COMPLETE`: When retrieval is finished successfully
- `PROCESSING` → `FAILED`: When an error occurs during retrieval
- `COMPLETE` → `VALIDATED`: When quality metrics have been calculated