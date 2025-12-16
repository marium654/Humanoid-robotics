/**
 * Chat Message Component
 *
 * This component displays individual messages in the chat interface.
 */

import React from 'react';
import PropTypes from 'prop-types';
import Source from './Source';
import { formatTimestamp } from '../../utils/dateUtils';
import styles from './styles.module.css';

const ChatMessage = ({ message }) => {
  if (!message) return null;

  const { sender, content, timestamp, status, confidence, sources } = message;

  // Determine message styling based on sender
  const messageClass = sender === 'user'
    ? `${styles.message} ${styles.userMessage}`
    : `${styles.message} ${styles.systemMessage}`;

  // Format timestamp
  const formattedTime = formatTimestamp(timestamp);

  // Determine confidence indicator class
  let confidenceClass = '';
  let confidenceIcon = '';
  if (confidence !== undefined) {
    if (confidence >= 0.8) {
      confidenceClass = `${styles.confidenceIndicator} ${styles.confidenceHigh}`;
      confidenceIcon = '🟢';
    } else if (confidence >= 0.5) {
      confidenceClass = `${styles.confidenceIndicator} ${styles.confidenceMedium}`;
      confidenceIcon = '🟡';
    } else {
      confidenceClass = `${styles.confidenceIndicator} ${styles.confidenceLow}`;
      confidenceIcon = '🔴';
    }
  }

  // Get confidence label
  const getConfidenceLabel = (confidence) => {
    if (confidence >= 0.8) return 'High confidence';
    if (confidence >= 0.5) return 'Moderate confidence';
    return 'Low confidence - verify information';
  };

  // Determine ARIA labels based on message type
  const ariaLabel = sender === 'user'
    ? `Your message: ${content}`
    : `Assistant response: ${content}`;

  return (
    <div
      className={messageClass}
      role="log"
      aria-label={ariaLabel}
      aria-live={sender === 'user' ? 'polite' : 'assertive'}
    >
      <div className={styles.messageContent}>{content}</div>

      {/* Confidence indicator for system messages */}
      {sender !== 'user' && confidence !== undefined && (
        <div
          className={confidenceClass}
          title={`${getConfidenceLabel(confidence)} (${(confidence * 100).toFixed(0)}%)`}
          aria-label={`Confidence level: ${getConfidenceLabel(confidence)} (${(confidence * 100).toFixed(0)}%)`}
        >
          <span className={styles.confidenceIcon} aria-hidden="true">{confidenceIcon}</span>
          <span className={styles.confidenceText}>
            {getConfidenceLabel(confidence)} ({(confidence * 100).toFixed(0)}%)
          </span>
        </div>
      )}

      {/* Sources for system messages */}
      {sender !== 'user' && sources && sources.length > 0 && (
        <div className={styles.sources} aria-label="Sources for this response">
          <strong>Sources:</strong>
          {sources.map((source, index) => (
            <Source key={`${message.id}-source-${index}`} source={source} compact={true} />
          ))}
        </div>
      )}

      {/* Timestamp */}
      {timestamp && (
        <div
          className={styles.timestamp}
          aria-label={`Message time: ${formattedTime}`}
        >
          {formattedTime}
        </div>
      )}

      {/* Status indicator for user messages */}
      {sender === 'user' && status && (
        <div
          className={styles.statusIndicator}
          aria-label={`Message status: ${status}`}
        >
          {status === 'sending' && 'Sending...'}
          {status === 'sent' && 'Sent'}
          {status === 'delivered' && 'Delivered'}
          {status === 'error' && 'Failed'}
        </div>
      )}
    </div>
  );
};

ChatMessage.propTypes = {
  message: PropTypes.shape({
    id: PropTypes.string.isRequired,
    content: PropTypes.string.isRequired,
    sender: PropTypes.oneOf(['user', 'system', 'assistant']).isRequired,
    timestamp: PropTypes.oneOfType([PropTypes.instanceOf(Date), PropTypes.string]),
    status: PropTypes.oneOf(['sending', 'sent', 'error', 'delivered']),
    confidence: PropTypes.number,
    sources: PropTypes.arrayOf(PropTypes.object)
  }).isRequired
};

export default ChatMessage;