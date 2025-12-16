/**
 * Date Utility Functions
 *
 * This module provides utility functions for formatting and working with dates.
 */

/**
 * Formats a timestamp to a human-readable string
 * @param {Date|string} timestamp - The timestamp to format
 * @returns {string} Formatted time string (e.g., "10:30 AM" or "2:45 PM")
 */
export const formatTimestamp = (timestamp) => {
  if (!timestamp) return '';

  const date = typeof timestamp === 'string' ? new Date(timestamp) : timestamp;

  // Check if the date is valid
  if (isNaN(date.getTime())) {
    return '';
  }

  // Format as HH:MM AM/PM
  return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
};

/**
 * Formats a timestamp to show relative time (e.g., "2 minutes ago")
 * @param {Date|string} timestamp - The timestamp to format
 * @returns {string} Formatted relative time string
 */
export const formatRelativeTime = (timestamp) => {
  if (!timestamp) return '';

  const date = typeof timestamp === 'string' ? new Date(timestamp) : timestamp;
  const now = new Date();
  const diffInSeconds = Math.floor((now - date) / 1000);

  if (diffInSeconds < 60) {
    return 'just now';
  } else if (diffInSeconds < 3600) {
    const minutes = Math.floor(diffInSeconds / 60);
    return `${minutes}m ago`;
  } else if (diffInSeconds < 86400) {
    const hours = Math.floor(diffInSeconds / 3600);
    return `${hours}h ago`;
  } else {
    const days = Math.floor(diffInSeconds / 86400);
    return `${days}d ago`;
  }
};

/**
 * Formats a date to a full string with date and time
 * @param {Date|string} timestamp - The timestamp to format
 * @returns {string} Formatted date and time string (e.g., "Dec 16, 2025 at 10:30 AM")
 */
export const formatFullDateTime = (timestamp) => {
  if (!timestamp) return '';

  const date = typeof timestamp === 'string' ? new Date(timestamp) : timestamp;

  // Check if the date is valid
  if (isNaN(date.getTime())) {
    return '';
  }

  return date.toLocaleString(undefined, {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  });
};

/**
 * Checks if a date is today
 * @param {Date|string} date - The date to check
 * @returns {boolean} True if the date is today, false otherwise
 */
export const isToday = (date) => {
  if (!date) return false;

  const checkDate = typeof date === 'string' ? new Date(date) : date;
  const today = new Date();

  return checkDate.getDate() === today.getDate() &&
    checkDate.getMonth() === today.getMonth() &&
    checkDate.getFullYear() === today.getFullYear();
};

/**
 * Checks if a date is yesterday
 * @param {Date|string} date - The date to check
 * @returns {boolean} True if the date is yesterday, false otherwise
 */
export const isYesterday = (date) => {
  if (!date) return false;

  const checkDate = typeof date === 'string' ? new Date(date) : date;
  const yesterday = new Date();
  yesterday.setDate(yesterday.getDate() - 1);

  return checkDate.getDate() === yesterday.getDate() &&
    checkDate.getMonth() === yesterday.getMonth() &&
    checkDate.getFullYear() === yesterday.getFullYear();
};