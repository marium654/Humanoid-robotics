/**
 * API Client for RAG Backend Communication
 *
 * This module provides functions to communicate with the RAG backend API
 * for question answering and retrieval functionality.
 */

// Base URL for the backend API - configurable via environment
const BACKEND_BASE_URL = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8000';

/**
 * Makes a request to the /ask endpoint to get an answer to a question
 * @param {string} question - The question to ask
 * @param {number} maxTokens - Maximum number of tokens in the response (default: 500)
 * @param {number} temperature - Temperature for response generation (default: 0.7)
 * @returns {Promise<Object>} The response from the backend
 */
export const askQuestion = async (question, maxTokens = 500, temperature = 0.7) => {
  try {
    // Validate inputs
    if (!question || question.trim().length === 0) {
      throw new Error('Question cannot be empty');
    }

    if (question.length > 10000) {
      throw new Error('Question exceeds maximum length of 10000 characters');
    }

    if (typeof maxTokens !== 'number' || maxTokens < 1 || maxTokens > 4000) {
      throw new Error('maxTokens must be between 1 and 4000');
    }

    if (typeof temperature !== 'number' || temperature < 0.0 || temperature > 2.0) {
      throw new Error('temperature must be between 0.0 and 2.0');
    }

    const response = await fetch(`${BACKEND_BASE_URL}/api/v1/ask`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        question: question.trim(),
        max_tokens: maxTokens,
        temperature: temperature
      })
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      throw new Error(`Backend error: ${response.status} - ${errorData.message || response.statusText}`);
    }

    return await response.json();
  } catch (error) {
    console.error('Error asking question:', error);
    throw error;
  }
};

/**
 * Makes a request to the /retrieve endpoint to get relevant document chunks
 * @param {string} query - The query text to search for
 * @param {number} topK - Number of top results to retrieve (default: 5)
 * @param {number} minSimilarityScore - Minimum similarity threshold (default: 0.5)
 * @returns {Promise<Object>} The response from the backend
 */
export const retrieveChunks = async (query, topK = 5, minSimilarityScore = 0.5) => {
  try {
    // Validate inputs
    if (!query || query.trim().length === 0) {
      throw new Error('Query cannot be empty');
    }

    if (query.length > 10000) {
      throw new Error('Query exceeds maximum length of 10000 characters');
    }

    if (typeof topK !== 'number' || topK < 1 || topK > 20) {
      throw new Error('topK must be between 1 and 20');
    }

    if (typeof minSimilarityScore !== 'number' || minSimilarityScore < 0.0 || minSimilarityScore > 1.0) {
      throw new Error('minSimilarityScore must be between 0.0 and 1.0');
    }

    const response = await fetch(`${BACKEND_BASE_URL}/api/v1/retrieve`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        query: query.trim(),
        top_k: topK,
        min_similarity_score: minSimilarityScore
      })
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      throw new Error(`Backend error: ${response.status} - ${errorData.message || response.statusText}`);
    }

    return await response.json();
  } catch (error) {
    console.error('Error retrieving chunks:', error);
    throw error;
  }
};

/**
 * Checks the health of the backend service
 * @returns {Promise<Object>} The health check response from the backend
 */
export const checkHealth = async () => {
  try {
    const response = await fetch(`${BACKEND_BASE_URL}/api/v1/health`, {
      method: 'GET',
    });

    if (!response.ok) {
      throw new Error(`Health check failed: ${response.status} - ${response.statusText}`);
    }

    return await response.json();
  } catch (error) {
    console.error('Error checking health:', error);
    throw error;
  }
};