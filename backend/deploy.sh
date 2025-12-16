#!/bin/bash
# Deployment script for RAG Chatbot API

set -e  # Exit on any error

# Configuration
SERVICE_NAME="rag-chatbot-api"
DOCKER_COMPOSE_FILE="docker-compose.yml"
ENV_FILE=".env"

echo "Starting deployment of $SERVICE_NAME..."

# Check if .env file exists
if [ ! -f "$ENV_FILE" ]; then
    echo "Error: $ENV_FILE file not found!"
    echo "Please create the .env file with required environment variables:"
    echo "COHERE_API_KEY="
    echo "QDRANT_URL="
    echo "QDRANT_API_KEY="
    echo "SITE_URL="
    exit 1
fi

# Check if docker-compose is available
if ! command -v docker-compose &> /dev/null; then
    echo "Error: docker-compose is not installed or not in PATH"
    exit 1
fi

echo "Pulling latest changes..."
git pull origin main || echo "Git not available or not in a git repository, continuing..."

echo "Building and starting services..."
docker-compose -f "$DOCKER_COMPOSE_FILE" up -d --build

echo "Waiting for service to be ready..."
sleep 10

# Check if the service is running
if docker-compose -f "$DOCKER_COMPOSE_FILE" ps | grep -q "Up"; then
    echo "✅ $SERVICE_NAME is running successfully!"
    echo "Service is available at: http://localhost:8000"

    # Show logs
    echo "Recent logs:"
    docker-compose -f "$DOCKER_COMPOSE_FILE" logs --tail=10 "$SERVICE_NAME"
else
    echo "❌ $SERVICE_NAME failed to start properly"
    echo "Check logs for details:"
    docker-compose -f "$DOCKER_COMPOSE_FILE" logs "$SERVICE_NAME"
    exit 1
fi

echo "Deployment completed successfully!"