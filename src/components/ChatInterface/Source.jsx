/**
 * Source Component
 *
 * This component displays source information for responses from the RAG backend.
 */

import React from 'react';
import PropTypes from 'prop-types';
import styles from './styles.module.css';

const Source = ({ source, compact = false }) => {
  if (!source) {
    return null;
  }

  const { chunkId, url, similarityScore, text } = source;

  // Format similarity score as percentage
  const similarityPercentage = similarityScore ? Math.round(similarityScore * 100) : 0;

  // Function to truncate text if needed
  const truncateText = (text, maxLength = 100) => {
    if (!text) return '';
    return text.length > maxLength ? `${text.substring(0, maxLength)}...` : text;
  };

  return (
    <div className={styles.sourceItem}>
      <div>
        <a
          href={url}
          target="_blank"
          rel="noopener noreferrer"
          className={styles.sourceLink}
        >
          {new URL(url).hostname} {chunkId && `(${chunkId})`}
        </a>
      </div>
      {!compact && text && (
        <div className={styles.sourceText}>
          "{truncateText(text, 150)}"
        </div>
      )}
      <div className={styles.similarityScore}>
        Relevance: {similarityPercentage}%
      </div>
    </div>
  );
};

Source.propTypes = {
  source: PropTypes.shape({
    chunkId: PropTypes.string,
    url: PropTypes.string.isRequired,
    similarityScore: PropTypes.number,
    text: PropTypes.string
  }).isRequired,
  compact: PropTypes.bool
};

export default Source;