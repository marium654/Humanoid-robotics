/**
 * Text Selection Detection Utility
 *
 * This module provides functions to detect and handle text selection on the page
 * for the RAG chat interface.
 */

/**
 * Gets the currently selected text on the page
 * @returns {string} The selected text, or empty string if no text is selected
 */
export const getSelectedText = () => {
  return window.getSelection ? window.getSelection().toString().trim() : '';
};

/**
 * Gets the context around the selected text (surrounding text)
 * @param {number} contextLength - Number of characters to include before and after selection
 * @returns {Object} Object containing selected text and surrounding context
 */
export const getSelectedTextWithContext = (contextLength = 100) => {
  const selection = window.getSelection ? window.getSelection() : null;

  if (!selection || selection.toString().trim() === '') {
    return { selectedText: '', context: '' };
  }

  const selectedText = selection.toString().trim();

  // Try to get the range to extract surrounding context
  if (selection.rangeCount > 0) {
    const range = selection.getRangeAt(0);
    const startRange = range.cloneRange();
    const endRange = range.cloneRange();

    // Expand range to include context
    startRange.collapse(true);
    startRange.setStart(range.startContainer, 0);
    const startOffset = Math.max(0, range.startOffset - contextLength);
    startRange.setStart(range.startContainer, startOffset);

    endRange.collapse(false);
    const endOffset = Math.min(range.endContainer.textContent.length, range.endOffset + contextLength);
    endRange.setEnd(range.endContainer, endOffset);

    // Extract context
    const startText = startRange.toString();
    const endText = endRange.toString();

    return {
      selectedText,
      context: startText + endText
    };
  }

  return { selectedText, context: selectedText };
};

/**
 * Highlights selected text with a visual indicator
 * @param {string} highlightClass - CSS class to apply to highlighted text
 */
export const highlightSelectedText = (highlightClass = 'selectedTextIndicator') => {
  const selectedText = getSelectedText();
  if (!selectedText) return;

  const selection = window.getSelection();
  if (!selection || selection.rangeCount === 0) return;

  const range = selection.getRangeAt(0);
  const newNode = document.createElement('span');
  newNode.className = highlightClass;
  range.surroundContents(newNode);
};

/**
 * Removes highlights from previously selected text
 * @param {string} highlightClass - CSS class to remove from highlighted text
 */
export const removeTextHighlights = (highlightClass = 'selectedTextIndicator') => {
  const highlightedElements = document.querySelectorAll(`.${highlightClass}`);
  highlightedElements.forEach(element => {
    const parent = element.parentNode;
    while (element.firstChild) {
      parent.insertBefore(element.firstChild, element);
    }
    parent.removeChild(element);
  });
};

/**
 * Gets the position of the current selection
 * @returns {Object} Object containing selection coordinates
 */
export const getSelectionPosition = () => {
  const selection = window.getSelection();
  if (!selection || selection.rangeCount === 0) {
    return null;
  }

  const range = selection.getRangeAt(0);
  const rect = range.getBoundingClientRect();

  return {
    x: rect.left + window.scrollX,
    y: rect.top + window.scrollY,
    width: rect.width,
    height: rect.height
  };
};

/**
 * Checks if text is currently selected on the page
 * @returns {boolean} True if text is selected, false otherwise
 */
export const isTextSelected = () => {
  return getSelectedText() !== '';
};

/**
 * Adds an event listener for text selection changes
 * @param {Function} callback - Function to call when text selection changes
 * @returns {Function} Function to remove the event listener
 */
export const addTextSelectionListener = (callback) => {
  const handleSelectionChange = () => {
    const selectedText = getSelectedText();
    callback(selectedText);
  };

  // For desktop browsers
  document.addEventListener('selectionchange', handleSelectionChange);

  // For mobile browsers - touch events
  document.addEventListener('touchend', handleSelectionChange);
  // Also add a slight delay for mobile selection which might not be ready immediately
  document.addEventListener('mouseup', () => {
    setTimeout(handleSelectionChange, 10);
  });

  // Return a function to remove the listener
  return () => {
    document.removeEventListener('selectionchange', handleSelectionChange);
    document.removeEventListener('touchend', handleSelectionChange);
    document.removeEventListener('mouseup', handleSelectionChange);
  };
};

/**
 * Gets the element that contains the current selection
 * @returns {Element|null} The element containing the selection or null
 */
export const getSelectionContainer = () => {
  const selection = window.getSelection();
  if (!selection || selection.rangeCount === 0) {
    return null;
  }

  const range = selection.getRangeAt(0);
  return range.commonAncestorContainer.nodeType === Node.ELEMENT_NODE
    ? range.commonAncestorContainer
    : range.commonAncestorContainer.parentElement;
};

/**
 * Detects if the user is on a mobile device
 * @returns {boolean} True if on mobile device, false otherwise
 */
export const isMobileDevice = () => {
  return /Android|webOS|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini/i.test(navigator.userAgent);
};

/**
 * Gets selected text with mobile-specific handling
 * @returns {string} The selected text, or empty string if no text is selected
 */
export const getSelectedTextMobile = () => {
  // On mobile, we use the same getSelectedText function but with awareness
  // of mobile-specific behaviors
  return getSelectedText();
};

/**
 * Adds a text selection listener with mobile-specific handling
 * @param {Function} callback - Function to call when text selection changes
 * @returns {Function} Function to remove the event listener
 */
export const addTextSelectionListenerMobile = (callback) => {
  const handleSelectionChange = () => {
    // Add a small delay on mobile to ensure selection is ready
    if (isMobileDevice()) {
      setTimeout(() => {
        const selectedText = getSelectedText();
        callback(selectedText);
      }, 50); // Slightly longer delay for mobile
    } else {
      const selectedText = getSelectedText();
      callback(selectedText);
    }
  };

  // For desktop browsers
  document.addEventListener('selectionchange', handleSelectionChange);

  // For mobile browsers - touch events and context menu
  document.addEventListener('touchend', handleSelectionChange);
  document.addEventListener('touchcancel', handleSelectionChange);
  document.addEventListener('contextmenu', handleSelectionChange);

  // Mouse events for both desktop and mobile
  document.addEventListener('mouseup', handleSelectionChange);

  // Return a function to remove the listener
  return () => {
    document.removeEventListener('selectionchange', handleSelectionChange);
    document.removeEventListener('touchend', handleSelectionChange);
    document.removeEventListener('touchcancel', handleSelectionChange);
    document.removeEventListener('contextmenu', handleSelectionChange);
    document.removeEventListener('mouseup', handleSelectionChange);
  };
};