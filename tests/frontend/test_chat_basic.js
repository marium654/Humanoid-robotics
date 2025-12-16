/**
 * Basic Chat Functionality Tests
 *
 * This file contains tests for the basic chat functionality.
 */

// Mock the modules that will be tested
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { vi, describe, it, expect, beforeEach, afterEach } from 'vitest';

// Import the components to test
import ChatContainer from '../../src/components/ChatInterface/ChatContainer';

// Mock the API client
vi.mock('../../src/utils/apiClient', () => ({
  askQuestion: vi.fn(),
  checkHealth: vi.fn(),
}));

// Mock the text selection utility
vi.mock('../../src/utils/textSelection', () => ({
  addTextSelectionListener: vi.fn(),
}));

// Import the mocked modules
const { askQuestion, checkHealth } = require('../../src/utils/apiClient');
const { addTextSelectionListener } = require('../../src/utils/textSelection');

describe('ChatContainer Basic Functionality', () => {
  beforeEach(() => {
    // Reset mocks before each test
    vi.resetAllMocks();

    // Mock successful API calls by default
    askQuestion.mockResolvedValue({
      answer: 'This is a test response',
      confidenceScore: 0.85,
      sources: [],
      metadata: {
        retrievalTimeMs: 100,
        agentProcessingTimeMs: 200,
        totalProcessingTimeMs: 300,
        retrievedChunksCount: 1,
        modelUsed: 'gpt-4'
      },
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
  });

  afterEach(() => {
    vi.clearAllMocks();
  });

  it('renders the chat container when opened', () => {
    render(<ChatContainer initialIsOpen={true} />);

    // Check that the chat header is present
    expect(screen.getByText('AI Assistant')).toBeInTheDocument();

    // Check that the message input area is present
    expect(screen.getByLabelText('Type your message')).toBeInTheDocument();

    // Check that the send button is present
    expect(screen.getByLabelText('Send message')).toBeInTheDocument();
  });

  it('toggles chat visibility when header is clicked', () => {
    render(<ChatContainer initialIsOpen={true} />);

    // Initially, chat should be open (header should be present)
    expect(screen.getByText('AI Assistant')).toBeInTheDocument();

    // Click the toggle button to minimize
    fireEvent.click(screen.getByLabelText('Minimize chat'));

    // Now the chat should be minimized, showing only the toggle button
    expect(screen.getByLabelText('Open chat')).toBeInTheDocument();
  });

  it('sends a message when user submits the form', async () => {
    render(<ChatContainer initialIsOpen={true} />);

    const messageInput = screen.getByLabelText('Type your message');
    const sendButton = screen.getByLabelText('Send message');

    // Type a message
    fireEvent.change(messageInput, { target: { value: 'Hello, world!' } });

    // Submit the message
    fireEvent.click(sendButton);

    // Wait for the API call to complete
    await waitFor(() => {
      expect(askQuestion).toHaveBeenCalledWith('Hello, world!');
    });

    // Check that the user message appears in the chat
    expect(screen.getByText('Hello, world!')).toBeInTheDocument();

    // Check that the response appears in the chat
    expect(screen.getByText('This is a test response')).toBeInTheDocument();
  });

  it('shows loading state while waiting for response', async () => {
    // Mock a delayed response
    askQuestion.mockImplementation(() =>
      new Promise(resolve =>
        setTimeout(() => resolve({
          answer: 'Delayed response',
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
        }), 100)
      )
    );

    render(<ChatContainer initialIsOpen={true} />);

    const messageInput = screen.getByLabelText('Type your message');
    const sendButton = screen.getByLabelText('Send message');

    // Type and submit a message
    fireEvent.change(messageInput, { target: { value: 'Test message' } });
    fireEvent.click(sendButton);

    // Check that loading indicator appears
    expect(screen.getByText('Thinking...')).toBeInTheDocument();

    // Wait for the response to appear
    await waitFor(() => {
      expect(screen.getByText('Delayed response')).toBeInTheDocument();
    });
  });

  it('shows error when API call fails', async () => {
    // Mock an API failure
    askQuestion.mockRejectedValue(new Error('Network error'));

    render(<ChatContainer initialIsOpen={true} />);

    const messageInput = screen.getByLabelText('Type your message');
    const sendButton = screen.getByLabelText('Send message');

    // Type and submit a message
    fireEvent.change(messageInput, { target: { value: 'Test message' } });
    fireEvent.click(sendButton);

    // Wait for the error to appear
    await waitFor(() => {
      expect(screen.getByText('Error: Network error')).toBeInTheDocument();
    });
  });

  it('disables send button when message is empty', () => {
    render(<ChatContainer initialIsOpen={true} />);

    const sendButton = screen.getByLabelText('Send message');

    // Initially, if there's no text, the button should be disabled
    expect(sendButton).toBeDisabled();

    // Add text to enable the button
    const messageInput = screen.getByLabelText('Type your message');
    fireEvent.change(messageInput, { target: { value: 'Hello' } });

    // Now the button should be enabled
    expect(sendButton).not.toBeDisabled();
  });

  it('shows confidence indicator for system responses', async () => {
    // Mock a response with high confidence
    askQuestion.mockResolvedValue({
      answer: 'High confidence response',
      confidenceScore: 0.92,
      sources: [],
      metadata: {
        retrievalTimeMs: 100,
        agentProcessingTimeMs: 200,
        totalProcessingTimeMs: 300,
        retrievedChunksCount: 1,
        modelUsed: 'gpt-4'
      },
      timestamp: new Date().toISOString()
    });

    render(<ChatContainer initialIsOpen={true} />);

    const messageInput = screen.getByLabelText('Type your message');
    const sendButton = screen.getByLabelText('Send message');

    // Submit a message
    fireEvent.change(messageInput, { target: { value: 'Test' } });
    fireEvent.click(sendButton);

    // Wait for the response
    await waitFor(() => {
      expect(screen.getByText('High confidence response')).toBeInTheDocument();
    });

    // Check that the confidence indicator is present
    expect(screen.getByText('High confidence')).toBeInTheDocument();
  });
});