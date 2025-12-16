/**
 * Confidence Indicator Display Tests
 *
 * This file contains tests for the confidence indicator display functionality.
 */

import { render, screen, waitFor } from '@testing-library/react';
import { vi, describe, it, expect, beforeEach, afterEach } from 'vitest';

// Import the component to test
import ChatMessage from '../../src/components/ChatInterface/ChatMessage';

describe('Confidence Indicator Display', () => {
  beforeEach(() => {
    // Reset any mocks before each test
    vi.clearAllMocks();
  });

  afterEach(() => {
    vi.clearAllMocks();
  });

  it('displays high confidence indicator correctly', () => {
    const message = {
      id: 'test_msg_1',
      content: 'This is a high confidence response',
      sender: 'system',
      timestamp: new Date(),
      confidence: 0.9,
      sources: []
    };

    render(<ChatMessage message={message} />);

    // Check that the message content is displayed
    expect(screen.getByText('This is a high confidence response')).toBeInTheDocument();

    // Check that the confidence indicator is displayed with correct label and percentage
    expect(screen.getByText('High confidence (90%)')).toBeInTheDocument();

    // Check that the confidence indicator has the correct styling class
    const confidenceElement = screen.getByText('High confidence (90%)').closest('div');
    expect(confidenceElement).toHaveClass('confidenceHigh');
    expect(confidenceElement).toHaveClass('confidenceIndicator');
  });

  it('displays moderate confidence indicator correctly', () => {
    const message = {
      id: 'test_msg_2',
      content: 'This is a moderate confidence response',
      sender: 'system',
      timestamp: new Date(),
      confidence: 0.65,
      sources: []
    };

    render(<ChatMessage message={message} />);

    // Check that the message content is displayed
    expect(screen.getByText('This is a moderate confidence response')).toBeInTheDocument();

    // Check that the confidence indicator is displayed with correct label and percentage
    expect(screen.getByText('Moderate confidence (65%)')).toBeInTheDocument();

    // Check that the confidence indicator has the correct styling class
    const confidenceElement = screen.getByText('Moderate confidence (65%)').closest('div');
    expect(confidenceElement).toHaveClass('confidenceMedium');
    expect(confidenceElement).toHaveClass('confidenceIndicator');
  });

  it('displays low confidence indicator correctly', () => {
    const message = {
      id: 'test_msg_3',
      content: 'This is a low confidence response',
      sender: 'system',
      timestamp: new Date(),
      confidence: 0.3,
      sources: []
    };

    render(<ChatMessage message={message} />);

    // Check that the message content is displayed
    expect(screen.getByText('This is a low confidence response')).toBeInTheDocument();

    // Check that the confidence indicator is displayed with correct label and percentage
    expect(screen.getByText('Low confidence - verify information (30%)')).toBeInTheDocument();

    // Check that the confidence indicator has the correct styling class
    const confidenceElement = screen.getByText('Low confidence - verify information (30%)').closest('div');
    expect(confidenceElement).toHaveClass('confidenceLow');
    expect(confidenceElement).toHaveClass('confidenceIndicator');
  });

  it('does not display confidence indicator for user messages', () => {
    const message = {
      id: 'test_msg_4',
      content: 'This is a user message',
      sender: 'user',
      timestamp: new Date(),
      status: 'delivered'
    };

    render(<ChatMessage message={message} />);

    // Check that the message content is displayed
    expect(screen.getByText('This is a user message')).toBeInTheDocument();

    // Check that no confidence indicator is displayed
    expect(screen.queryByText(/confidence/i)).not.toBeInTheDocument();
  });

  it('does not display confidence indicator when confidence is undefined', () => {
    const message = {
      id: 'test_msg_5',
      content: 'This is a system response without confidence',
      sender: 'system',
      timestamp: new Date(),
      sources: []
      // No confidence property
    };

    render(<ChatMessage message={message} />);

    // Check that the message content is displayed
    expect(screen.getByText('This is a system response without confidence')).toBeInTheDocument();

    // Check that no confidence indicator is displayed
    expect(screen.queryByText(/confidence/i)).not.toBeInTheDocument();
  });

  it('displays correct confidence percentage', () => {
    const message = {
      id: 'test_msg_6',
      content: 'Response with specific confidence',
      sender: 'system',
      timestamp: new Date(),
      confidence: 0.77,
      sources: []
    };

    render(<ChatMessage message={message} />);

    // Check that the message content is displayed
    expect(screen.getByText('Response with specific confidence')).toBeInTheDocument();

    // Check that the confidence is displayed with correct percentage
    expect(screen.getByText('Moderate confidence (77%)')).toBeInTheDocument();
  });

  it('displays confidence indicator with proper accessibility attributes', () => {
    const message = {
      id: 'test_msg_7',
      content: 'Accessibility test response',
      sender: 'system',
      timestamp: new Date(),
      confidence: 0.85,
      sources: []
    };

    render(<ChatMessage message={message} />);

    // Check that the confidence indicator has proper ARIA attributes
    const confidenceElement = screen.getByLabelText(/Confidence level:/i);
    expect(confidenceElement).toBeInTheDocument();
    expect(confidenceElement).toHaveAttribute('title', 'High confidence (85%)');
  });

  it('displays confidence indicator with icon', () => {
    const message = {
      id: 'test_msg_8',
      content: 'Response with confidence icon',
      sender: 'system',
      timestamp: new Date(),
      confidence: 0.92,
      sources: []
    };

    render(<ChatMessage message={message} />);

    // Check that the confidence indicator includes the icon
    const confidenceElement = screen.getByText('High confidence (92%)').closest('div');
    expect(confidenceElement).toBeInTheDocument();

    // Check that the icon is present (using aria-hidden since it's decorative)
    const iconElement = confidenceElement.querySelector('.confidenceIcon');
    expect(iconElement).toBeInTheDocument();
    expect(iconElement).toHaveAttribute('aria-hidden', 'true');
  });

  it('handles confidence value at boundary correctly', () => {
    // Test confidence exactly at 0.8 boundary (should be high confidence)
    const highConfidenceMessage = {
      id: 'test_msg_9a',
      content: 'High confidence at boundary',
      sender: 'system',
      timestamp: new Date(),
      confidence: 0.8,
      sources: []
    };

    render(<ChatMessage message={highConfidenceMessage} />);

    expect(screen.getByText('High confidence (80%)')).toBeInTheDocument();

    // Test confidence just below 0.8 boundary (should be medium confidence)
    const mediumConfidenceMessage = {
      id: 'test_msg_9b',
      content: 'Medium confidence just below boundary',
      sender: 'system',
      timestamp: new Date(),
      confidence: 0.79,
      sources: []
    };

    render(<ChatMessage message={mediumConfidenceMessage} />);

    expect(screen.getByText('Moderate confidence (79%)')).toBeInTheDocument();

    // Test confidence exactly at 0.5 boundary (should be medium confidence)
    const mediumConfidenceMessage2 = {
      id: 'test_msg_9c',
      content: 'Medium confidence at boundary',
      sender: 'system',
      timestamp: new Date(),
      confidence: 0.5,
      sources: []
    };

    render(<ChatMessage message={mediumConfidenceMessage2} />);

    expect(screen.getByText('Moderate confidence (50%)')).toBeInTheDocument();

    // Test confidence just below 0.5 boundary (should be low confidence)
    const lowConfidenceMessage = {
      id: 'test_msg_9d',
      content: 'Low confidence just below boundary',
      sender: 'system',
      timestamp: new Date(),
      confidence: 0.49,
      sources: []
    };

    render(<ChatMessage message={lowConfidenceMessage} />);

    expect(screen.getByText('Low confidence - verify information (49%)')).toBeInTheDocument();
  });
});