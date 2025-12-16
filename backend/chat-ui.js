/**
 * Basic UI component for RAG Chatbot integration
 * This script can be integrated into the Docusaurus site
 */

class RAGChatbot {
    constructor(apiBaseUrl = '/api') {
        this.apiBaseUrl = apiBaseUrl;
        this.chatContainer = null;
        this.inputField = null;
        this.sendButton = null;
        this.messagesContainer = null;
        this.initializeChatUI();
    }

    initializeChatUI() {
        // Create the chat interface elements
        // Initialize session ID for conversation tracking
        this.sessionId = this.generateSessionId();

        this.createChatElements();

        // Add event listeners
        this.sendButton.addEventListener('click', () => this.sendMessage());
        this.inputField.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });

        // Load conversation history if available
        this.loadConversationHistory();
    }

    createChatElements() {
        // Create main chat container
        this.chatContainer = document.createElement('div');
        this.chatContainer.id = 'rag-chatbot-container';
        this.chatContainer.className = 'rag-chatbot-container';
        this.chatContainer.innerHTML = `
            <div class="rag-chatbot-header">
                <h3>Book Assistant</h3>
                <button id="rag-chatbot-close">✕</button>
            </div>
            <div id="rag-messages-container" class="rag-messages-container">
                <div class="rag-welcome-message">
                    Hello! I'm your book assistant. Ask me anything about the content in this book.
                </div>
            </div>
            <div class="rag-input-area">
                <textarea
                    id="rag-question-input"
                    class="rag-question-input"
                    placeholder="Ask a question about the book content..."
                    rows="1"
                ></textarea>
                <button id="rag-send-button" class="rag-send-button">Send</button>
            </div>
        `;

        // Add styles
        this.addChatStyles();

        // Add to the page
        document.body.appendChild(this.chatContainer);

        // Get references to elements
        this.inputField = document.getElementById('rag-question-input');
        this.sendButton = document.getElementById('rag-send-button');
        this.messagesContainer = document.getElementById('rag-messages-container');

        // Close button
        document.getElementById('rag-chatbot-close').addEventListener('click', () => {
            this.chatContainer.style.display = 'none';
        });

        // Auto-resize textarea
        this.inputField.addEventListener('input', this.autoResize.bind(this));
    }

    generateSessionId() {
        // Generate a unique session ID for conversation tracking
        return 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
    }

    async loadConversationHistory() {
        try {
            const response = await fetch(`${this.apiBaseUrl}/conversation/${this.sessionId}`);

            if (response.ok) {
                const conversation = await response.json();
                const history = conversation.history || [];

                // Clear existing messages except the welcome message
                const welcomeMessage = this.messagesContainer.querySelector('.rag-welcome-message');
                this.messagesContainer.innerHTML = '';
                if (welcomeMessage) {
                    this.messagesContainer.appendChild(welcomeMessage);
                }

                // Add each message from history
                history.forEach(msg => {
                    const messageDiv = document.createElement('div');
                    messageDiv.className = `rag-message rag-${msg.role}-message`;
                    messageDiv.textContent = msg.content;

                    // Add citations if available
                    if (msg.citations && msg.citations.length > 0) {
                        const citationsDiv = document.createElement('div');
                        citationsDiv.className = 'rag-citations';

                        msg.citations.forEach((citation, index) => {
                            const citationLink = document.createElement('a');
                            citationLink.href = citation.url;
                            citationLink.textContent = `Source ${index + 1}`;
                            citationLink.className = 'rag-citation';
                            citationLink.target = '_blank';

                            const citationContainer = document.createElement('div');
                            citationContainer.appendChild(citationLink);
                            citationsDiv.appendChild(citationContainer);
                        });

                        messageDiv.appendChild(citationsDiv);
                    }

                    this.messagesContainer.appendChild(messageDiv);
                });

                // Scroll to bottom
                this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;
            }
        } catch (error) {
            console.error('Error loading conversation history:', error);
        }
    }

    addChatStyles() {
        const style = document.createElement('style');
        style.textContent = `
            .rag-chatbot-container {
                position: fixed;
                bottom: 20px;
                right: 20px;
                width: 400px;
                height: 500px;
                border: 1px solid #ddd;
                border-radius: 10px;
                box-shadow: 0 4px 12px rgba(0,0,0,0.15);
                display: flex;
                flex-direction: column;
                background: white;
                z-index: 10000;
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            }

            .rag-chatbot-header {
                padding: 15px;
                background: #4f46e5;
                color: white;
                border-top-left-radius: 10px;
                border-top-right-radius: 10px;
                display: flex;
                justify-content: space-between;
                align-items: center;
            }

            .rag-chatbot-header h3 {
                margin: 0;
                font-size: 16px;
            }

            #rag-chatbot-close {
                background: none;
                border: none;
                color: white;
                font-size: 18px;
                cursor: pointer;
                padding: 0;
                width: 24px;
                height: 24px;
                display: flex;
                align-items: center;
                justify-content: center;
            }

            #rag-messages-container {
                flex: 1;
                padding: 15px;
                overflow-y: auto;
                display: flex;
                flex-direction: column;
                gap: 10px;
            }

            .rag-welcome-message {
                padding: 10px;
                background: #f3f4f6;
                border-radius: 8px;
                font-size: 14px;
                color: #4b5563;
            }

            .rag-message {
                max-width: 80%;
                padding: 10px 15px;
                border-radius: 18px;
                font-size: 14px;
                line-height: 1.4;
                position: relative;
            }

            .rag-user-message {
                align-self: flex-end;
                background: #4f46e5;
                color: white;
                border-bottom-right-radius: 4px;
            }

            .rag-bot-message {
                align-self: flex-start;
                background: #f3f4f6;
                color: #1f2937;
                border-bottom-left-radius: 4px;
            }

            .rag-citations {
                font-size: 12px;
                margin-top: 5px;
                color: #6b7280;
            }

            .rag-citation {
                display: block;
                margin: 3px 0;
                color: #4f46e5;
                text-decoration: none;
            }

            .rag-citation:hover {
                text-decoration: underline;
            }

            .rag-confidence {
                font-size: 11px;
                color: #6b7280;
                margin-top: 3px;
            }

            .rag-input-area {
                padding: 15px;
                border-top: 1px solid #eee;
                display: flex;
                gap: 10px;
            }

            .rag-question-input {
                flex: 1;
                padding: 10px 12px;
                border: 1px solid #d1d5db;
                border-radius: 20px;
                resize: none;
                overflow: hidden;
                font-family: inherit;
                font-size: 14px;
                max-height: 100px;
            }

            .rag-question-input:focus {
                outline: none;
                border-color: #4f46e5;
                box-shadow: 0 0 0 2px rgba(79, 70, 229, 0.1);
            }

            .rag-send-button {
                background: #4f46e5;
                color: white;
                border: none;
                border-radius: 20px;
                padding: 10px 16px;
                cursor: pointer;
                font-weight: 500;
            }

            .rag-send-button:hover {
                background: #4338ca;
            }

            .rag-send-button:disabled {
                background: #d1d5db;
                cursor: not-allowed;
            }

            .rag-typing-indicator {
                padding: 10px 15px;
                background: #f3f4f6;
                border-radius: 18px;
                align-self: flex-start;
                font-size: 14px;
                color: #6b7280;
            }
        `;
        document.head.appendChild(style);
    }

    autoResize() {
        this.inputField.style.height = 'auto';
        this.inputField.style.height = Math.min(this.inputField.scrollHeight, 100) + 'px';
    }

    async sendMessage() {
        const question = this.inputField.value.trim();
        if (!question) return;

        // Add user message to UI
        this.addMessage(question, 'user');
        this.inputField.value = '';
        this.autoResize();

        // Disable input while processing
        this.inputField.disabled = true;
        this.sendButton.disabled = true;
        this.sendButton.textContent = '...';

        try {
            // Show typing indicator
            const typingElement = this.addTypingIndicator();

            // Call the API with conversation support
            const response = await fetch(`${this.apiBaseUrl}/conversation-search`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    query: question,
                    session_id: this.sessionId,
                    top_k: 3,
                    min_score: 0.3
                })
            });

            if (!response.ok) {
                throw new Error(`API request failed: ${response.status}`);
            }

            const data = await response.json();

            // Remove typing indicator
            this.messagesContainer.removeChild(typingElement);

            if (data.results && data.results.length > 0) {
                // Format and display the response
                const answer = this.formatResponse(data.results);
                this.addMessage(answer, 'bot', data.results);
            } else {
                this.addMessage("I couldn't find relevant information in the book for your question.", 'bot');
            }
        } catch (error) {
            console.error('Error sending message:', error);
            // Remove typing indicator
            const typingElements = this.messagesContainer.querySelectorAll('.rag-typing-indicator');
            typingElements.forEach(el => el.remove());

            this.addMessage(`Sorry, I encountered an error: ${error.message}`, 'bot');
        } finally {
            // Re-enable input
            this.inputField.disabled = false;
            this.sendButton.disabled = false;
            this.sendButton.textContent = 'Send';
        }
    }

    formatResponse(results) {
        // Take the highest confidence result as the main answer
        const topResult = results[0];
        return topResult.content;
    }

    addMessage(content, sender, results = null) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `rag-message rag-${sender}-message`;

        if (sender === 'user') {
            messageDiv.textContent = content;
        } else {
            // For bot messages, include citations if available
            messageDiv.innerHTML = `<div>${content}</div>`;

            if (results) {
                const citationsDiv = document.createElement('div');
                citationsDiv.className = 'rag-citations';

                results.forEach((result, index) => {
                    if (result.url) {
                        const citationLink = document.createElement('a');
                        citationLink.href = result.url;
                        citationLink.textContent = `Source ${index + 1}`;
                        citationLink.className = 'rag-citation';
                        citationLink.target = '_blank';

                        const confidenceSpan = document.createElement('span');
                        confidenceSpan.className = 'rag-confidence';
                        confidenceSpan.textContent = `(${result.confidence_percentage}%)`;

                        const citationContainer = document.createElement('div');
                        citationContainer.appendChild(citationLink);
                        citationContainer.appendChild(confidenceSpan);

                        citationsDiv.appendChild(citationContainer);
                    }
                });

                messageDiv.appendChild(citationsDiv);
            }
        }

        this.messagesContainer.appendChild(messageDiv);

        // Scroll to bottom
        this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;

        return messageDiv;
    }

    addTypingIndicator() {
        const typingDiv = document.createElement('div');
        typingDiv.className = 'rag-typing-indicator';
        typingDiv.textContent = 'Thinking...';
        this.messagesContainer.appendChild(typingDiv);

        // Scroll to bottom
        this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;

        return typingDiv;
    }

    // Method to ask about selected text
    async askAboutSelection() {
        const selectedText = window.getSelection().toString().trim();
        if (!selectedText) {
            alert('Please select some text first');
            return;
        }

        if (selectedText.length > 1000) {
            alert('Please select a smaller portion of text');
            return;
        }

        // Pre-fill the input with a query about the selected text
        this.inputField.value = `What does this text mean: "${selectedText.substring(0, 200)}${selectedText.length > 200 ? '...' : ''}"`;
        this.autoResize();
    }
}

// Initialize the chatbot when the page loads
document.addEventListener('DOMContentLoaded', () => {
    // Create an instance of the chatbot
    const chatbot = new RAGChatbot();

    // Add a button to ask about selected text
    const selectionButton = document.createElement('button');
    selectionButton.textContent = 'Ask about selected text';
    selectionButton.id = 'ask-about-selection';
    selectionButton.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: #4f46e5;
        color: white;
        border: none;
        border-radius: 5px;
        padding: 8px 12px;
        cursor: pointer;
        z-index: 10001;
        font-size: 14px;
    `;

    selectionButton.addEventListener('click', () => {
        chatbot.askAboutSelection();
    });

    document.body.appendChild(selectionButton);

    // Hide the button when text is not selected
    document.addEventListener('mouseup', () => {
        const selectedText = window.getSelection().toString().trim();
        selectionButton.style.display = selectedText ? 'block' : 'none';
    });
});