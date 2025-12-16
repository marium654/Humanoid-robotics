/**
 * Chat Interface Integration Tests
 *
 * This file contains integration tests for the chat interface components.
 */

// Mock the modules that will be tested
import { render, screen, fireEvent, waitFor, within } from '@testing-library/react';
import { vi, describe, it, expect, beforeEach, afterEach } from 'vitest';

// Import the components to test
import ChatContainer from '../../src/components/ChatInterface/ChatContainer';
import ChatMessage from '../../src/components/ChatInterface/ChatMessage';
import MessageInput from '../../src/components/ChatInterface/MessageInput';
import MessageList from '../../src/components/ChatInterface/MessageList';

// Mock the API client
vi.mock('../../src/utils/apiClient', () => ({
  askQuestion: vi.fn(),
  retrieveChunks: vi.fn(),
  checkHealth: vi.fn(),
}));

// Mock the text selection utility
vi.mock('../../src/utils/textSelection', () => ({
  addTextSelectionListener: vi.fn(),
  getSelectedText: vi.fn(),
}));

// Import the mocked modules
const { askQuestion, retrieveChunks, checkHealth } = require('../../src/utils/apiClient');
const { addTextSelectionListener, getSelectedText } = require('../../src/utils/textSelection');

describe('Chat Interface Integration Tests', () => {
  beforeEach(() => {
    // Reset mocks before each test
    vi.resetAllMocks();

    // Mock successful API calls by default
    askQuestion.mockResolvedValue({
      answer: 'This is a test response',
      confidenceScore: 0.85,
      sources: [
        {
          chunk_id: 'test_chunk_1',
          url: 'https://example.com/test',
          similarity_score: 0.9,
          text: 'This is a relevant text snippet'
        }
      ],
      metadata: {
        retrievalTimeMs: 100,
        agentProcessingTimeMs: 200,
        totalProcessingTimeMs: 300,
        retrievedChunksCount: 1,
        modelUsed: 'gpt-4'
      },
      timestamp: new Date().toISOString()
    });

    retrieveChunks.mockResolvedValue({
      queryId: 'test_query_1',
      retrievedChunks: [
        {
          chunk_id: 'test_chunk_1',
          text: 'This is a retrieved text chunk',
          url: 'https://example.com/test',
          chunk_index: 1,
          similarity_score: 0.85
        }
      ],
      retrievalTimeMs: 150,
      totalChunksFound: 1,
      timestamp: new Date().toISOString()
    });

    checkHealth.mockResolvedValue({
      status: 'healthy',
      timestamp: new Date().toISOString(),
      dependencies: {},
      response_time_ms: 50
    });

    // Mock the text selection listener
    addTextSelectionListener.mockImplementation((callback) => {
      // Return a function to remove the listener
      return () => {};
    });

    getSelectedText.mockReturnValue('');
  });

  afterEach(() => {
    vi.clearAllMocks();
  });

  it('completes full message flow from input to display', async () => {
    render(<ChatContainer initialIsOpen={true} />);

    const messageInput = screen.getByLabelText('Type your message');
    const sendButton = screen.getByLabelText('Send message');

    // Type a message
    fireEvent.change(messageInput, { target: { value: 'What are the key principles of humanoid robotics?' } });

    // Submit the message
    fireEvent.click(sendButton);

    // Wait for the API call to complete and response to appear
    await waitFor(() => {
      expect(askQuestion).toHaveBeenCalledWith('What are the key principles of humanoid robotics?');
    });

    // Check that the user message appears in the chat
    expect(screen.getByText('What are the key principles of humanoid robotics?')).toBeInTheDocument();

    // Check that the response appears in the chat
    expect(screen.getByText('This is a test response')).toBeInTheDocument();

    // Check that the response includes the source
    expect(screen.getByText('example.com')).toBeInTheDocument();
  });

  it('properly displays message history with multiple exchanges', async () => {
    render(<ChatContainer initialIsOpen={true} />);

    const messageInput = screen.getByLabelText('Type your message');

    // Send first message
    fireEvent.change(messageInput, { target: { value: 'First question' } });
    fireEvent.click(screen.getByLabelText('Send message'));

    // Wait for first response
    await waitFor(() => {
      expect(screen.getByText('First question')).toBeInTheDocument();
    });

    // Send second message
    fireEvent.change(messageInput, { target: { value: 'Second question' } });
    fireEvent.click(screen.getByLabelText('Send message'));

    // Wait for second response
    await waitFor(() => {
      expect(screen.getByText('Second question')).toBeInTheDocument();
    });

    // Verify both messages are in the chat history
    expect(screen.getByText('First question')).toBeInTheDocument();
    expect(screen.getByText('This is a test response')).toBeInTheDocument();
    expect(screen.getByText('Second question')).toBeInTheDocument();
  });

  it('handles API errors gracefully and maintains UI state', async () => {
    // Mock an API failure
    askQuestion.mockRejectedValue(new Error('Backend service unavailable'));

    render(<ChatContainer initialIsOpen={true} />);

    const messageInput = screen.getByLabelText('Type your message');
    const sendButton = screen.getByLabelText('Send message');

    // Type and submit a message
    fireEvent.change(messageInput, { target: { value: 'Test message' } });
    fireEvent.click(sendButton);

    // Wait for the error to appear
    await waitFor(() => {
      expect(screen.getByText('Error: Backend service unavailable')).toBeInTheDocument();
    });

    // Verify that the input is still functional after the error
    fireEvent.change(messageInput, { target: { value: 'Second message' } });
    expect(messageInput.value).toBe('Second message');
  });

  it('correctly toggles between open and closed states', () => {
    const { rerender } = render(<ChatContainer initialIsOpen={true} />);

    // Initially open - should show chat header
    expect(screen.getByText('AI Assistant')).toBeInTheDocument();

    // Click to close
    fireEvent.click(screen.getByLabelText('Minimize chat'));

    // Should now show the toggle button instead of the full interface
    expect(screen.getByLabelText('Open chat')).toBeInTheDocument();

    // Click to open again
    fireEvent.click(screen.getByLabelText('Open chat'));

    // Should show the full interface again
    expect(screen.getByText('AI Assistant')).toBeInTheDocument();
  });

  it('passes proper props between components', async () => {
    render(<ChatContainer initialIsOpen={true} />);

    // Check that the MessageInput receives the proper props
    const messageInput = screen.getByLabelText('Type your message');
    expect(messageInput).toBeInTheDocument();

    // Submit a message to trigger the flow
    fireEvent.change(messageInput, { target: { value: 'Test message for prop flow' } });
    fireEvent.click(screen.getByLabelText('Send message'));

    // Wait for the response to appear
    await waitFor(() => {
      expect(askQuestion).toHaveBeenCalledWith('Test message for prop flow');
    });

    // Check that the response message appears with proper styling
    const responseElement = screen.getByText('This is a test response');
    expect(responseElement.closest('[aria-label="Assistant response: This is a test response"]')).toBeInTheDocument();
  });

  it('maintains proper accessibility attributes throughout interaction', async () => {
    render(<ChatContainer initialIsOpen={true} />);

    // Check initial accessibility attributes
    const chatContainer = screen.getByLabelText('AI Assistant Chat');
    expect(chatContainer).toHaveAttribute('role', 'region');

    const messagesContainer = screen.getByLabelText('Chat messages');
    expect(messagesContainer).toHaveAttribute('role', 'log');
    expect(messagesContainer).toHaveAttribute('aria-live', 'polite');

    const messageInput = screen.getByLabelText('Type your message');
    expect(messageInput).toHaveAttribute('aria-required', 'true');

    // Submit a message
    fireEvent.change(messageInput, { target: { value: 'Accessibility test' } });
    fireEvent.click(screen.getByLabelText('Send message'));

    // Wait for the response
    await waitFor(() => {
      expect(screen.getByText('This is a test response')).toBeInTheDocument();
    });

    // Check that the response message has proper accessibility attributes
    const responseMessage = screen.getByLabelText('Assistant response: This is a test response');
    expect(responseMessage).toHaveAttribute('aria-live', 'assertive');
  });

  it('correctly handles loading states across components', async () => {
    // Mock a delayed response
    askQuestion.mockImplementation(() =>
      new Promise(resolve =>
        setTimeout(() => resolve({
          answer: 'Delayed response for loading test',
          confidenceScore: 0.75,
          sources: [],
          metadata: {
            retrievalTimeMs: 100,
            agentProcessingTimeMs: 200,
            totalProcessingTimeMs: 300,
            retrievedChunksCount: 1,
            modelUsed: 'gpt-4'
          },
          timestamp: new Date().toISOString()
        }), 200)
      )
    );

    render(<ChatContainer initialIsOpen={true} />);

    const messageInput = screen.getByLabelText('Type your message');
    const sendButton = screen.getByLabelText('Send message');

    // Submit a message
    fireEvent.change(messageInput, { target: { value: 'Loading test' } });
    fireEvent.click(sendButton);

    // Check that loading indicator appears
    expect(screen.getByText('Thinking...')).toBeInTheDocument();

    // Check that the input is disabled during loading
    expect(messageInput).toHaveAttribute('aria-disabled', 'true');

    // Wait for the response to appear
    await waitFor(() => {
      expect(screen.getByText('Delayed response for loading test')).toBeInTheDocument();
    });

    // Check that the input is re-enabled after response
    expect(messageInput).not.toHaveAttribute('aria-disabled', 'true');
  });
});