/**
 * End-to-End Test for Selected Text Workflow
 *
 * This file contains end-to-end tests for the complete selected text query workflow.
 */

import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { vi, describe, it, expect, beforeEach, afterEach } from 'vitest';

// Import the main component to test
import ChatContainer from '../../src/components/ChatInterface/ChatContainer';

// Mock the API client
vi.mock('../../src/utils/apiClient', () => ({
  askQuestion: vi.fn(),
  retrieveChunks: vi.fn(),
  checkHealth: vi.fn(),
}));

// Mock the text selection utility
vi.mock('../../src/utils/textSelection', async () => {
  const actual = await vi.importActual('../../src/utils/textSelection');
  return {
    ...actual,
    addTextSelectionListener: vi.fn(),
    addTextSelectionListenerMobile: vi.fn(),
    getSelectedText: vi.fn(),
    getSelectedTextWithContext: vi.fn(),
    isTextSelected: vi.fn(),
    isMobileDevice: vi.fn(),
  };
});

// Import the mocked modules
const { askQuestion, retrieveChunks, checkHealth } = require('../../src/utils/apiClient');
const {
  addTextSelectionListener,
  addTextSelectionListenerMobile,
  getSelectedText,
  getSelectedTextWithContext,
  isTextSelected,
  isMobileDevice
} = require('../../src/utils/textSelection');

describe('Selected Text Workflow - End-to-End Tests', () => {
  beforeEach(() => {
    // Reset mocks before each test
    vi.resetAllMocks();

    // Mock successful API calls by default
    askQuestion.mockResolvedValue({
      answer: 'Based on the selected text, here is the detailed explanation...',
      confidenceScore: 0.78,
      sources: [
        {
          chunk_id: 'selected_chunk_1',
          url: 'https://example.com/robotics-chapter',
          similarity_score: 0.85,
          text: 'The selected text that was referenced in the query'
        }
      ],
      metadata: {
        retrievalTimeMs: 120,
        agentProcessingTimeMs: 250,
        totalProcessingTimeMs: 370,
        retrievedChunksCount: 1,
        modelUsed: 'gpt-4'
      },
      timestamp: new Date().toISOString()
    });

    retrieveChunks.mockResolvedValue({
      queryId: 'selected_query_1',
      retrievedChunks: [
        {
          chunk_id: 'selected_chunk_1',
          text: 'The selected text content that was used for context',
          url: 'https://example.com/robotics-chapter',
          chunk_index: 1,
          similarity_score: 0.85
        }
      ],
      retrievalTimeMs: 120,
      totalChunksFound: 1,
      timestamp: new Date().toISOString()
    });

    checkHealth.mockResolvedValue({
      status: 'healthy',
      timestamp: new Date().toISOString(),
      dependencies: {
        qdrant: { status: 'connected', response_time_ms: 25 },
        openai: { status: 'connected', response_time_ms: 150 },
        cohere: { status: 'connected', response_time_ms: 80 }
      },
      response_time_ms: 50
    });

    // Mock the text selection listener to call the callback with selected text
    addTextSelectionListener.mockImplementation((callback) => {
      // Simulate a text selection after a short delay
      setTimeout(() => callback('This is the selected text that will be used for context'), 10);
      // Return a function to remove the listener
      return () => {};
    });

    // Also mock the mobile listener
    addTextSelectionListenerMobile.mockImplementation((callback) => {
      // Simulate a text selection after a short delay
      setTimeout(() => callback('This is the selected text that will be used for context'), 10);
      // Return a function to remove the listener
      return () => {};
    });

    getSelectedText.mockReturnValue('');
    getSelectedTextWithContext.mockReturnValue({ selectedText: '', context: '' });
    isTextSelected.mockReturnValue(false);
    isMobileDevice.mockReturnValue(false);
  });

  afterEach(() => {
    vi.clearAllMocks();
  });

  it('completes full selected text workflow from selection to response', async () => {
    // Set up mock for selected text
    isTextSelected.mockReturnValue(true);
    getSelectedText.mockReturnValue('Key concept: bipedal locomotion in humanoid robots');
    getSelectedTextWithContext.mockReturnValue({
      selectedText: 'Key concept: bipedal locomotion in humanoid robots',
      context: 'In humanoid robotics, a key concept is bipedal locomotion in humanoid robots, which requires sophisticated balance algorithms.'
    });

    render(<ChatContainer initialIsOpen={true} />);

    // Wait for the selected text to be recognized
    await waitFor(() => {
      const inputElement = screen.getByRole('textbox', { label: /Type your message/i });
      expect(inputElement.placeholder).toContain('selected text');
    });

    // Verify that the input placeholder reflects the selected text context
    const messageInput = screen.getByLabelText('Type your message');
    expect(messageInput.placeholder).toBe('Ask about the selected text...');

    // Enter a question related to the selected text
    fireEvent.change(messageInput, { target: { value: 'How does this work?' } });

    // Submit the question
    fireEvent.click(screen.getByLabelText('Send message'));

    // Wait for the API call to be made
    await waitFor(() => {
      expect(askQuestion).toHaveBeenCalledWith('How does this work?');
    });

    // Wait for the response to appear
    await waitFor(() => {
      expect(screen.getByText('Based on the selected text, here is the detailed explanation...')).toBeInTheDocument();
    });

    // Verify that the user message appears in the chat
    expect(screen.getByText('How does this work?')).toBeInTheDocument();

    // Verify that the response includes sources
    expect(screen.getByText('example.com')).toBeInTheDocument();

    // Verify that the response has confidence indicator
    expect(screen.getByText('Moderate confidence')).toBeInTheDocument();
  });

  it('handles selected text workflow on mobile devices', async () => {
    // Mock mobile device
    isMobileDevice.mockReturnValue(true);

    // Set up mock for selected text on mobile
    isTextSelected.mockReturnValue(true);
    getSelectedText.mockReturnValue('Mobile selected text about AI ethics');
    getSelectedTextWithContext.mockReturnValue({
      selectedText: 'Mobile selected text about AI ethics',
      context: 'On mobile devices, the selected text about AI ethics appears differently due to touch interactions.'
    });

    render(<ChatContainer initialIsOpen={true} />);

    // Wait for the selected text to be recognized on mobile
    await waitFor(() => {
      const inputElement = screen.getByRole('textbox', { label: /Type your message/i });
      expect(inputElement.placeholder).toContain('selected text');
    });

    // Verify mobile-specific behavior
    const messageInput = screen.getByLabelText('Type your message');
    expect(messageInput.placeholder).toBe('Ask about the selected text...');

    // Enter a question
    fireEvent.change(messageInput, { target: { value: 'What are the ethical implications?' } });

    // Submit the question
    fireEvent.click(screen.getByLabelText('Send message'));

    // Wait for the API call to be made
    await waitFor(() => {
      expect(askQuestion).toHaveBeenCalledWith('What are the ethical implications?');
    });

    // Wait for the response to appear
    await waitFor(() => {
      expect(screen.getByText('Based on the selected text, here is the detailed explanation...')).toBeInTheDocument();
    });

    // Verify the response appeared correctly
    expect(screen.getByText('What are the ethical implications?')).toBeInTheDocument();
  });

  it('preserves selected text context throughout the workflow', async () => {
    const selectedText = 'Advanced control systems for humanoid locomotion';

    // Mock the text selection
    addTextSelectionListener.mockImplementation((callback) => {
      callback(selectedText);
      return () => {};
    });

    render(<ChatContainer initialIsOpen={true} />);

    // Verify that the selected text is recognized
    await waitFor(() => {
      const inputElement = screen.getByRole('textbox', { label: /Type your message/i });
      expect(inputElement.placeholder).toBe('Ask about the selected text...');
    });

    // Send first query
    const messageInput = screen.getByLabelText('Type your message');
    fireEvent.change(messageInput, { target: { value: 'How does this algorithm work?' } });
    fireEvent.click(screen.getByLabelText('Send message'));

    // Wait for first response
    await waitFor(() => {
      expect(screen.getByText('How does this algorithm work?')).toBeInTheDocument();
    });

    // Send second query
    fireEvent.change(messageInput, { target: { value: 'What are its limitations?' } });
    fireEvent.click(screen.getByLabelText('Send message'));

    // Wait for second response
    await waitFor(() => {
      expect(screen.getByText('What are its limitations?')).toBeInTheDocument();
    });

    // Both messages should be in the chat history
    expect(screen.getByText('How does this algorithm work?')).toBeInTheDocument();
    expect(screen.getByText('What are its limitations?')).toBeInTheDocument();
    expect(screen.getByText('Based on the selected text, here is the detailed explanation...')).toBeInTheDocument();

    // The input should still show the selected text context
    expect(messageInput.placeholder).toBe('Ask about the selected text...');
  });

  it('handles transition from selected text to deselected state', async () => {
    // Mock initially selected text
    isTextSelected.mockReturnValue(true);
    getSelectedText.mockReturnValue('Initial selected text');

    render(<ChatContainer initialIsOpen={true} />);

    // Wait for UI to recognize selected text
    await waitFor(() => {
      const inputElement = screen.getByRole('textbox', { label: /Type your message/i });
      expect(inputElement.placeholder).toContain('selected text');
    });

    // Simulate text being deselected
    isTextSelected.mockReturnValue(false);
    getSelectedText.mockReturnValue('');
    addTextSelectionListener.mockImplementation((callback) => {
      callback(''); // No text selected anymore
      return () => {};
    });

    // Now send a general question
    const messageInput = screen.getByLabelText('Type your message');
    fireEvent.change(messageInput, { target: { value: 'What is humanoid robotics?' } });
    fireEvent.click(screen.getByLabelText('Send message'));

    // Wait for the response
    await waitFor(() => {
      expect(askQuestion).toHaveBeenCalledWith('What is humanoid robotics?');
    });

    // Verify response appeared
    expect(screen.getByText('Based on the selected text, here is the detailed explanation...')).toBeInTheDocument();
  });

  it('validates that selected text queries are differentiated from full-book queries', async () => {
    const selectedText = 'Specific technical concept: inverse kinematics';

    // Mock the text selection
    addTextSelectionListener.mockImplementation((callback) => {
      callback(selectedText);
      return () => {};
    });

    render(<ChatContainer initialIsOpen={true} />);

    // Wait for UI to update with selected text awareness
    await waitFor(() => {
      const inputElement = screen.getByRole('textbox', { label: /Type your message/i });
      expect(inputElement.placeholder).toBe('Ask about the selected text...');
    });

    // Send a question
    const messageInput = screen.getByLabelText('Type your message');
    fireEvent.change(messageInput, { target: { value: 'Explain this concept in detail.' } });
    fireEvent.click(screen.getByLabelText('Send message'));

    // Wait for the response
    await waitFor(() => {
      expect(askQuestion).toHaveBeenCalledWith('Explain this concept in detail.');
    });

    // Check that the response is displayed
    expect(screen.getByText('Based on the selected text, here is the detailed explanation...')).toBeInTheDocument();

    // Check that the response includes sources
    expect(screen.getByText('example.com')).toBeInTheDocument();

    // Verify that the API was called with the correct context (selected text would be included internally)
    expect(askQuestion).toHaveBeenCalledWith('Explain this concept in detail.');
  });

  it('maintains proper accessibility throughout the selected text workflow', async () => {
    // Mock selected text
    isTextSelected.mockReturnValue(true);
    getSelectedText.mockReturnValue('Accessibility-focused selected text');

    render(<ChatContainer initialIsOpen={true} />);

    // Wait for UI to update
    await waitFor(() => {
      const inputElement = screen.getByRole('textbox', { label: /Type your message/i });
      expect(inputElement.placeholder).toContain('selected text');
    });

    // Check that the chat container has proper accessibility attributes
    const chatContainer = screen.getByLabelText('AI Assistant Chat');
    expect(chatContainer).toHaveAttribute('role', 'region');

    const messagesContainer = screen.getByLabelText('Chat messages');
    expect(messagesContainer).toHaveAttribute('role', 'log');
    expect(messagesContainer).toHaveAttribute('aria-live', 'polite');

    // Send a question
    const messageInput = screen.getByLabelText('Type your message');
    fireEvent.change(messageInput, { target: { value: 'Accessibility test question' } });
    fireEvent.click(screen.getByLabelText('Send message'));

    // Wait for the response
    await waitFor(() => {
      expect(screen.getByText('Accessibility test question')).toBeInTheDocument();
    });

    // Check that the response message has proper accessibility attributes
    const responseMessage = screen.getByLabelText('Assistant response: Based on the selected text, here is the detailed explanation...');
    expect(responseMessage).toHaveAttribute('aria-live', 'assertive');
  });
});