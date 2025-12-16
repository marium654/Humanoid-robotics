/**
 * Chat Container Component
 *
 * This is the main component that manages the chat interface state and functionality.
 */

import React, { useState, useEffect, useRef } from 'react';
import PropTypes from 'prop-types';
import ChatMessage from './ChatMessage';
import MessageInput from './MessageInput';
import MessageList from './MessageList';
import Source from './Source';
import { askQuestion, checkHealth } from '../../utils/apiClient';
import { addTextSelectionListener, getSelectedText, addTextSelectionListenerMobile } from '../../utils/textSelection';
import styles from './styles.module.css';

const ChatContainer = ({
  initialIsOpen = false,
  backendUrl = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8000'
}) => {
  const [isOpen, setIsOpen] = useState(initialIsOpen);
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [selectedText, setSelectedText] = useState('');
  const [backendStatus, setBackendStatus] = useState('connected');

  const messagesEndRef = useRef(null);

  // Scroll to bottom of messages when new messages are added
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Set up text selection listener
  useEffect(() => {
    // Use mobile-specific listener if on mobile device
    const removeListener = addTextSelectionListenerMobile((selectedText) => {
      setSelectedText(selectedText);
    });

    // Check backend health on initial load
    const checkBackendHealth = async () => {
      try {
        await checkHealth();
        setBackendStatus('connected');
      } catch (err) {
        console.error('Backend health check failed:', err);
        setBackendStatus('disconnected');
      }
    };

    checkBackendHealth();

    return () => {
      removeListener();
    };
  }, []);

  const handleSendMessage = async (content) => {
    if (!content.trim() || isLoading) return;

    // Add user message to chat
    const userMessageId = `msg_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
    const userMessage = {
      id: userMessageId,
      content: content.trim(),
      sender: 'user',
      timestamp: new Date(),
      status: 'sending'
    };

    setMessages(prev => [...prev, userMessage]);
    setIsLoading(true);
    setError(null);

    try {
      // Prepare the query context based on whether we have selected text
      const queryContext = {
        queryText: content.trim(),
        selectedText: selectedText || undefined,
        queryType: selectedText ? 'selected-text' : 'full-book'
      };

      // Call the backend API
      const response = await askQuestion(content.trim());

      // Create system message with response
      const systemMessage = {
        id: `msg_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
        content: response.answer,
        sender: 'system',
        timestamp: new Date(),
        status: 'delivered',
        confidence: response.confidenceScore,
        sources: response.sources
      };

      // Update user message status and add system response
      setMessages(prev =>
        prev.map(msg =>
          msg.id === userMessageId
            ? { ...msg, status: 'delivered' }
            : msg
        ).concat(systemMessage)
      );
    } catch (err) {
      console.error('Error sending message:', err);
      setError(err.message);

      // Update user message to show error
      setMessages(prev =>
        prev.map(msg =>
          msg.id === userMessageId
            ? { ...msg, status: 'error' }
            : msg
        )
      );
    } finally {
      setIsLoading(false);
    }
  };

  const toggleChat = () => {
    setIsOpen(!isOpen);
  };

  const clearChat = () => {
    setMessages([]);
    setError(null);
  };

  // If chat is closed, show only the toggle button
  if (!isOpen) {
    return (
      <button className={styles.chatToggleButton} onClick={toggleChat} aria-label="Open chat">
        💬
      </button>
    );
  }

  return (
    <div
      className={styles.chatContainer}
      role="region"
      aria-label="AI Assistant Chat"
      tabIndex={-1}
    >
      <div
        className={styles.chatHeader}
        onClick={toggleChat}
        onKeyDown={(e) => {
          if (e.key === 'Enter' || e.key === ' ') {
            e.preventDefault();
            toggleChat();
          }
        }}
        role="button"
        tabIndex={0}
        aria-expanded={isOpen}
        aria-label="Chat header"
      >
        <h3>AI Assistant</h3>
        <button
          className={styles.toggleButton}
          onClick={toggleChat}
          onKeyDown={(e) => {
            if (e.key === 'Enter' || e.key === ' ') {
              e.preventDefault();
              toggleChat();
            }
          }}
          aria-label="Minimize chat"
          tabIndex={0}
        >
          −
        </button>
      </div>

      <div
        className={styles.messagesContainer}
        role="log"
        aria-label="Chat messages"
        aria-live="polite"
      >
        {backendStatus === 'disconnected' && (
          <div
            className={styles.errorMessage}
            role="alert"
            aria-label="Backend connection warning"
          >
            Warning: Cannot connect to backend service. Some features may not work.
          </div>
        )}

        {error && (
          <div
            className={styles.errorMessage}
            role="alert"
            aria-live="assertive"
            aria-label="Error message"
          >
            Error: {error}
            <div className={styles.errorActions}>
              <button
                className={styles.retryButton}
                onClick={() => setError(null)}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' || e.key === ' ') {
                    e.preventDefault();
                    setError(null);
                  }
                }}
                aria-label="Dismiss error"
                tabIndex={0}
              >
                Dismiss
              </button>
            </div>
          </div>
        )}

        {/* Confirmation UI for selected text */}
        {selectedText && (
          <div
            className={styles.selectedTextConfirmation}
            role="region"
            aria-label="Selected text confirmation"
          >
            <div className={styles.selectedTextContent}>
              <strong>Selected text:</strong> "{selectedText.substring(0, 100)}{selectedText.length > 100 ? '...' : ''}"
            </div>
            <div className={styles.selectedTextActions}>
              <button
                className={styles.clearSelectionButton}
                onClick={() => setSelectedText('')}
                aria-label="Clear selected text"
              >
                Clear
              </button>
            </div>
          </div>
        )}

        <MessageList messages={messages} />

        {isLoading && (
          <div
            className={styles.loadingIndicator}
            role="status"
            aria-label="Loading response"
            aria-live="polite"
          >
            <div className={styles.loadingDots}>
              <div className={styles.loadingDot}></div>
              <div className={styles.loadingDot}></div>
              <div className={styles.loadingDot}></div>
            </div>
            <span>Thinking...</span>
          </div>
        )}

        <div ref={messagesEndRef} aria-hidden="true" />
      </div>

      <MessageInput
        onSendMessage={handleSendMessage}
        isLoading={isLoading}
        selectedText={selectedText}
      />
    </div>
  );
};

ChatContainer.propTypes = {
  initialIsOpen: PropTypes.bool,
  backendUrl: PropTypes.string
};

export default ChatContainer;