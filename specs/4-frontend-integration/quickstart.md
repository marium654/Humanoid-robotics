# Quickstart Guide: RAG Pipeline Spec 4: Frontend Integration with Backend

## Overview
This guide provides the essential information to get started with implementing the RAG frontend integration with the Docusaurus book. The implementation will add an embedded chat interface that connects to the RAG backend for contextual question answering.

## Prerequisites

### Development Environment
- Node.js (v16 or higher)
- npm or yarn package manager
- Git for version control
- Docusaurus development dependencies

### Backend Requirements
- RAG backend server running (from Spec 3 implementation)
- API endpoints accessible (ask, retrieve, health)
- Valid API keys for OpenAI, Cohere, and Qdrant (as configured in backend)

### Frontend Dependencies
- React (v17 or higher) - part of Docusaurus
- CSS modules or Tailwind CSS
- Fetch API or Axios for HTTP requests

## Setup Steps

### 1. Clone and Navigate to Project
```bash
cd /path/to/your/humanoid-robotics-book
```

### 2. Install Required Dependencies
If adding new dependencies for the chat component:
```bash
npm install --save-dev @docusaurus/module-type-aliases @docusaurus/types
```

### 3. Create Chat Component Directory
```bash
mkdir src/components/ChatInterface
```

## Implementation Sequence

### Phase 1: Basic Component Structure
1. Create the main ChatContainer component
2. Implement basic UI elements (input field, message display)
3. Add CSS styling for the chat interface
4. Test component rendering in isolation

### Phase 2: API Integration
1. Create API client module for backend communication
2. Implement functions to call `/api/v1/ask` endpoint
3. Add error handling for API failures
4. Test API connectivity with backend

### Phase 3: Advanced Features
1. Implement selected-text query functionality
2. Add confidence indicator display
3. Create loading and error states
4. Implement response streaming (if supported)

### Phase 4: Docusaurus Integration
1. Integrate chat component into Docusaurus layout
2. Add the component to all book pages
3. Test navigation and routing compatibility
4. Optimize for GitHub Pages deployment

## Key Files to Create/Modify

### Component Files
- `src/components/ChatInterface/ChatContainer.js` - Main chat component
- `src/components/ChatInterface/ChatMessage.js` - Individual message component
- `src/components/ChatInterface/MessageInput.js` - Input component
- `src/components/ChatInterface/styles.module.css` - Component styling

### API Client
- `src/utils/apiClient.js` - HTTP client for backend communication

### Docusaurus Integration
- `src/theme/Root.js` or `docusaurus.config.js` - To add global chat component

## Configuration

### Environment Variables
Create/update `.env` file in the Docusaurus root:
```
REACT_APP_BACKEND_URL=http://localhost:8000  # Adjust to your backend URL
REACT_APP_BACKEND_API_KEY=your-api-key-if-required
```

### Backend URL Configuration
The backend URL should be configurable to support both development and production environments.

## Testing Approach

### Local Development
1. Start the Docusaurus development server: `npm run start`
2. Start the RAG backend server
3. Test chat functionality with local backend
4. Verify all user scenarios work correctly

### Production Testing
1. Build the Docusaurus site: `npm run build`
2. Test the built site locally: `npm run serve`
3. Deploy to GitHub Pages and verify functionality
4. Test cross-origin requests and security

## Common Issues and Solutions

### CORS Issues
- Ensure the backend has proper CORS configuration
- Backend should allow requests from your frontend domain

### Component Integration
- Use Docusaurus' MDX capabilities to embed components
- Consider using a floating button to toggle chat visibility
- Ensure component doesn't interfere with page layout

### API Communication
- Verify backend endpoints are accessible from frontend
- Check authentication requirements
- Implement proper error handling for network issues

## Next Steps

After completing the quickstart:
1. Review the detailed implementation plan in `plan.md`
2. Examine the data models in `data-model.md`
3. Study the API contracts in the `contracts/` directory
4. Follow the research findings in `research.md`
5. Begin with Phase 2 implementation tasks in the plan

## Deployment

### GitHub Pages
1. Ensure all assets are properly optimized
2. Verify cross-origin requests work in production
3. Test all functionality in the deployed environment
4. Monitor performance and user experience metrics