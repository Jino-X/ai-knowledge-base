#!/bin/bash

# AI Knowledge Base Deployment Script
# Usage: ./scripts/deploy.sh [environment]
# Environment: local, staging, production

set -e

ENVIRONMENT=${1:-production}
PROJECT_NAME="ai-knowledge-base"

echo "🚀 Deploying AI Knowledge Base to $ENVIRONMENT environment..."

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    print_error "Docker is not running. Please start Docker and try again."
    exit 1
fi

# Check if environment file exists
if [ "$ENVIRONMENT" = "production" ]; then
    ENV_FILE=".env.prod"
elif [ "$ENVIRONMENT" = "staging" ]; then
    ENV_FILE=".env.staging"
else
    ENV_FILE=".env"
fi

if [ ! -f "$ENV_FILE" ]; then
    print_error "Environment file $ENV_FILE not found!"
    print_warning "Please copy .env.example to $ENV_FILE and configure it."
    exit 1
fi

# Validate required environment variables
print_status "Validating environment configuration..."
source "$ENV_FILE"

required_vars=("SECRET_KEY" "DATABASE_URL" "OPENAI_API_KEY")
for var in "${required_vars[@]}"; do
    if [ -z "${!var}" ]; then
        print_error "Required environment variable $var is not set in $ENV_FILE"
        exit 1
    fi
done

# Build and deploy based on environment
case $ENVIRONMENT in
    "local")
        print_status "Starting local development environment..."
        docker-compose up -d --build
        ;;
    "staging"|"production")
        print_status "Deploying to $ENVIRONMENT environment..."
        
        # Use production docker-compose file
        COMPOSE_FILE="docker-compose.prod.yml"
        
        if [ ! -f "$COMPOSE_FILE" ]; then
            print_error "Production compose file $COMPOSE_FILE not found!"
            exit 1
        fi
        
        # Pull latest images and rebuild
        docker-compose -f "$COMPOSE_FILE" --env-file "$ENV_FILE" pull
        docker-compose -f "$COMPOSE_FILE" --env-file "$ENV_FILE" build --no-cache
        
        # Stop existing containers
        docker-compose -f "$COMPOSE_FILE" --env-file "$ENV_FILE" down
        
        # Start services
        docker-compose -f "$COMPOSE_FILE" --env-file "$ENV_FILE" up -d
        
        # Wait for services to be healthy
        print_status "Waiting for services to be healthy..."
        sleep 30
        
        # Run database migrations
        print_status "Running database migrations..."
        docker-compose -f "$COMPOSE_FILE" --env-file "$ENV_FILE" exec -T api alembic upgrade head
        
        # Create initial superuser if needed
        print_status "Creating initial superuser (if needed)..."
        docker-compose -f "$COMPOSE_FILE" --env-file "$ENV_FILE" exec -T api python -c "
from app.db.init_db import init_db
import asyncio
asyncio.run(init_db())
" || print_warning "Superuser creation skipped (may already exist)"
        ;;
    *)
        print_error "Unknown environment: $ENVIRONMENT"
        print_warning "Supported environments: local, staging, production"
        exit 1
        ;;
esac

# Health check
print_status "Performing health check..."
sleep 10

if [ "$ENVIRONMENT" = "local" ]; then
    HEALTH_URL="http://localhost:8000/health"
else
    HEALTH_URL="http://localhost:8000/health"
fi

if curl -f "$HEALTH_URL" > /dev/null 2>&1; then
    print_status "✅ Deployment successful! API is healthy."
    print_status "🔗 API URL: $HEALTH_URL"
    print_status "📚 API Docs: ${HEALTH_URL%/health}/docs"
else
    print_error "❌ Health check failed. Please check the logs:"
    if [ "$ENVIRONMENT" = "local" ]; then
        echo "docker-compose logs api"
    else
        echo "docker-compose -f $COMPOSE_FILE logs api"
    fi
    exit 1
fi

# Show running services
print_status "Running services:"
if [ "$ENVIRONMENT" = "local" ]; then
    docker-compose ps
else
    docker-compose -f "$COMPOSE_FILE" ps
fi

print_status "🎉 Deployment completed successfully!"
