/**
 * Message Input Component
 *
 * This component provides the input area for users to type and send messages.
 */

import React, { useState, useRef, useEffect } from 'react';
import PropTypes from 'prop-types';
import styles from './styles.module.css';

const MessageInput = ({ onSendMessage, isLoading, selectedText }) => {
  const [inputValue, setInputValue] = useState('');
  const textareaRef = useRef(null);

  // Auto-resize textarea based on content
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = Math.min(textareaRef.current.scrollHeight, 100) + 'px';
    }
  }, [inputValue]);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (inputValue.trim() && !isLoading) {
      onSendMessage(inputValue);
      setInputValue('');
    }
  };

  const handleKeyDown = (e) => {
    // Submit on Enter (without Shift)
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  return (
    <form className={styles.inputArea} onSubmit={handleSubmit} role="form" aria-label="Chat message input">
      <textarea
        ref={textareaRef}
        className={styles.messageInput}
        value={inputValue}
        onChange={(e) => setInputValue(e.target.value)}
        onKeyDown={handleKeyDown}
        placeholder={selectedText
          ? "Ask about the selected text..."
          : "Ask a question about the content..."
        }
        disabled={isLoading}
        rows={1}
        aria-label="Type your message"
        aria-disabled={isLoading}
        aria-required="true"
        autoComplete="off"
      />
      <button
        type="submit"
        className={styles.sendButton}
        disabled={isLoading || !inputValue.trim()}
        aria-label="Send message"
        aria-disabled={isLoading || !inputValue.trim()}
      >
        {isLoading ? (
          <span aria-label="Sending message" aria-live="polite">⏳</span>
        ) : (
          <span aria-label="Send message">➤</span>
        )}
      </button>
    </form>
  );
};

MessageInput.propTypes = {
  onSendMessage: PropTypes.func.isRequired,
  isLoading: PropTypes.bool,
  selectedText: PropTypes.string
};

export default MessageInput;