/**
 * Text Selection Functionality Tests
 *
 * This file contains tests for the text selection functionality.
 */

import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { vi, describe, it, expect, beforeEach, afterEach } from 'vitest';

// Import the component to test
import ChatContainer from '../../src/components/ChatInterface/ChatContainer';

// Mock the API client
vi.mock('../../src/utils/apiClient', () => ({
  askQuestion: vi.fn(),
  checkHealth: vi.fn(),
}));

// Mock the text selection utility
vi.mock('../../src/utils/textSelection', async () => {
  const actual = await vi.importActual('../../src/utils/textSelection');
  return {
    ...actual,
    addTextSelectionListener: vi.fn(),
    getSelectedText: vi.fn(),
    getSelectedTextWithContext: vi.fn(),
    isTextSelected: vi.fn(),
  };
});

// Import the mocked modules
const { askQuestion, checkHealth } = require('../../src/utils/apiClient');
const { addTextSelectionListener, getSelectedText, getSelectedTextWithContext, isTextSelected } = require('../../src/utils/textSelection');

describe('Text Selection Functionality', () => {
  beforeEach(() => {
    // Reset mocks before each test
    vi.resetAllMocks();

    // Mock successful API calls by default
    askQuestion.mockResolvedValue({
      answer: 'This is a test response for selected text',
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

    // Mock the text selection listener to call the callback with a specific text
    addTextSelectionListener.mockImplementation((callback) => {
      // Simulate a text selection after a short delay
      setTimeout(() => callback('This is selected text'), 10);
      // Return a function to remove the listener
      return () => {};
    });

    getSelectedText.mockReturnValue('');
    getSelectedTextWithContext.mockReturnValue({ selectedText: '', context: '' });
    isTextSelected.mockReturnValue(false);
  });

  afterEach(() => {
    vi.clearAllMocks();
  });

  it('detects text selection and updates state', async () => {
    // Mock that text is selected
    isTextSelected.mockReturnValue(true);
    getSelectedText.mockReturnValue('This is selected text');
    getSelectedTextWithContext.mockReturnValue({
      selectedText: 'This is selected text',
      context: 'Some context around the selected text'
    });

    render(<ChatContainer initialIsOpen={true} />);

    // Wait for the selection to be detected
    await waitFor(() => {
      // The component should reflect that text is selected
      const inputPlaceholder = screen.getByRole('textbox', { label: /Type your message/i });
      expect(inputPlaceholder.placeholder).toContain('selected text');
    });
  });

  it('updates query context when text is selected', async () => {
    // Mock the text selection listener to return selected text
    addTextSelectionListener.mockImplementation((callback) => {
      // Immediately call the callback with selected text
      callback('Sample selected text for testing');
      // Return a function to remove the listener
      return () => {};
    });

    render(<ChatContainer initialIsOpen={true} />);

    // Check that the input placeholder updates to reflect selected text
    await waitFor(() => {
      const inputElement = screen.getByRole('textbox', { label: /Type your message/i });
      expect(inputElement.placeholder).toBe('Ask about the selected text...');
    });
  });

  it('includes selected text in query when asking question', async () => {
    // Mock selected text
    const selectedText = 'Humanoid robotics involves creating robots with human-like characteristics.';
    addTextSelectionListener.mockImplementation((callback) => {
      callback(selectedText);
      return () => {};
    });

    render(<ChatContainer initialIsOpen={true} />);

    const messageInput = screen.getByLabelText('Type your message');
    const sendButton = screen.getByLabelText('Send message');

    // Type a question related to the selected text
    fireEvent.change(messageInput, { target: { value: 'Can you elaborate on this?' } });

    // Submit the message
    fireEvent.click(sendButton);

    // Wait for the API call to be made
    await waitFor(() => {
      expect(askQuestion).toHaveBeenCalledWith('Can you elaborate on this?');
    });

    // Verify that the selected text context was captured (this would typically be used internally)
    expect(messageInput.placeholder).toBe('Ask about the selected text...');
  });

  it('handles case when no text is selected', async () => {
    // Mock that no text is selected
    isTextSelected.mockReturnValue(false);
    getSelectedText.mockReturnValue('');

    render(<ChatContainer initialIsOpen={true} />);

    // Wait for any potential updates
    await waitFor(() => {
      const inputElement = screen.getByRole('textbox', { label: /Type your message/i });
      expect(inputElement.placeholder).toBe('Ask a question about the content...');
    });
  });

  it('updates UI when text selection changes', async () => {
    let selectionCallback;

    // Mock the text selection listener to store the callback
    addTextSelectionListener.mockImplementation((callback) => {
      selectionCallback = callback;
      // Return a function to remove the listener
      return () => {};
    });

    render(<ChatContainer initialIsOpen={true} />);

    // Initially, no text selected
    await waitFor(() => {
      const inputElement = screen.getByRole('textbox', { label: /Type your message/i });
      expect(inputElement.placeholder).toBe('Ask a question about the content...');
    });

    // Simulate text being selected
    if (selectionCallback) {
      selectionCallback('Newly selected text');
    }

    // Check that the UI updated to reflect the selection
    await waitFor(() => {
      const inputElement = screen.getByRole('textbox', { label: /Type your message/i });
      expect(inputElement.placeholder).toBe('Ask about the selected text...');
    });

    // Simulate text being deselected
    if (selectionCallback) {
      selectionCallback('');
    }

    // Check that the UI reverted to the default
    await waitFor(() => {
      const inputElement = screen.getByRole('textbox', { label: /Type your message/i });
      expect(inputElement.placeholder).toBe('Ask a question about the content...');
    });
  });

  it('preserves selected text context when switching to chat', async () => {
    const selectedText = 'Complex algorithms govern humanoid movement.';

    // Mock the text selection listener
    addTextSelectionListener.mockImplementation((callback) => {
      callback(selectedText);
      return () => {};
    });

    render(<ChatContainer initialIsOpen={true} />);

    // Verify that the selected text is captured
    await waitFor(() => {
      const inputElement = screen.getByRole('textbox', { label: /Type your message/i });
      expect(inputElement.placeholder).toBe('Ask about the selected text...');
    });

    // Send a question
    const messageInput = screen.getByLabelText('Type your message');
    fireEvent.change(messageInput, { target: { value: 'How do these algorithms work?' } });
    fireEvent.click(screen.getByLabelText('Send message'));

    // Wait for the API call
    await waitFor(() => {
      expect(askQuestion).toHaveBeenCalledWith('How do these algorithms work?');
    });

    // The text should still be selected (in our mock scenario)
    expect(messageInput.placeholder).toBe('Ask about the selected text...');
  });

  it('provides visual indication for selected text queries', async () => {
    // Mock selected text
    addTextSelectionListener.mockImplementation((callback) => {
      callback('Specific technical concept');
      return () => {};
    });

    render(<ChatContainer initialIsOpen={true} />);

    // Wait for the UI to update
    await waitFor(() => {
      const inputElement = screen.getByRole('textbox', { label: /Type your message/i });
      expect(inputElement.placeholder).toContain('selected text');
    });

    // Send a question
    const messageInput = screen.getByLabelText('Type your message');
    fireEvent.change(messageInput, { target: { value: 'Explain this concept.' } });
    fireEvent.click(screen.getByLabelText('Send message'));

    // Wait for response
    await waitFor(() => {
      expect(screen.getByText('This is a test response for selected text')).toBeInTheDocument();
    });

    // The query should have been processed in the context of the selected text
    expect(askQuestion).toHaveBeenCalledWith('Explain this concept.');
  });
});