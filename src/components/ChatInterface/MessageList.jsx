/**
 * Message List Component
 *
 * This component displays the list of chat messages in the conversation.
 */

import React from 'react';
import PropTypes from 'prop-types';
import ChatMessage from './ChatMessage';
import styles from './styles.module.css';

const MessageList = ({ messages }) => {
  if (!messages || messages.length === 0) {
    return (
      <div className={styles.emptyState}>
        <p>Ask a question to get started!</p>
      </div>
    );
  }

  return (
    <div className={styles.messageList}>
      {messages.map((message) => (
        <ChatMessage key={message.id} message={message} />
      ))}
    </div>
  );
};

MessageList.propTypes = {
  messages: PropTypes.arrayOf(PropTypes.object)
};

export default MessageList;