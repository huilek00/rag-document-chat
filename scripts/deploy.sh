#!/bin/bash
# scripts/deploy.sh - Main Deployment Script

set -e

echo "🚀 RAG Document Chat Deployment Script"
echo "======================================="

# Configuration
ENVIRONMENT=${1:-development}
COMPOSE_FILE=""

case $ENVIRONMENT in
    "development"|"dev")
        COMPOSE_FILE="docker-compose.yml"
        echo "📋 Deploying to DEVELOPMENT environment"
        ;;
    "production"|"prod")
        COMPOSE_FILE="docker-compose.prod.yml"
        echo "📋 Deploying to PRODUCTION environment"
        ;;
    *)
        echo "❌ Invalid environment. Use 'development' or 'production'"
        exit 1
        ;;
esac

# Pre-deployment checks
echo "🔍 Running pre-deployment checks..."

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed"
    exit 1
fi

# Check if docker-compose is available
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed"
    exit 1
fi

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "❌ .env file not found"
    echo "Please create .env file with required variables"
    exit 1
fi

# Validate .env file
if ! grep -q "GROQ_API_KEY" .env; then
    echo "❌ GROQ_API_KEY not found in .env file"
    exit 1
fi

echo "✅ Pre-deployment checks passed"

# Build and deploy
echo "🏗️  Building and deploying containers..."

# Stop existing containers
echo "🛑 Stopping existing containers..."
docker-compose -f $COMPOSE_FILE down 2>/dev/null || true

# Remove old images (optional)
read -p "Remove old Docker images? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "🧹 Cleaning up old images..."
    docker image prune -f
fi

# Build and start containers
echo "🚀 Starting new deployment..."
docker-compose -f $COMPOSE_FILE up --build -d

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 10

# Health checks
echo "🏥 Running health checks..."

# Check API health
API_URL="http://localhost:8000"
if [ "$ENVIRONMENT" = "production" ]; then
    API_URL="https://localhost"
fi

for i in {1..30}; do
    if curl -f "$API_URL/health" &>/dev/null; then
        echo "✅ API is healthy"
        break
    else
        echo "⏳ Waiting for API... ($i/30)"
        sleep 2
    fi
    
    if [ $i -eq 30 ]; then
        echo "❌ API failed to start"
        docker-compose -f $COMPOSE_FILE logs api
        exit 1
    fi
done

# Check frontend health
FRONTEND_URL="http://localhost:8501"
if [ "$ENVIRONMENT" = "production" ]; then
    FRONTEND_URL="https://localhost"
fi

if curl -f "$FRONTEND_URL" &>/dev/null; then
    echo "✅ Frontend is healthy"
else
    echo "⚠️  Frontend may not be ready yet"
fi

# Display deployment info
echo ""
echo "🎉 Deployment completed successfully!"
echo "======================================"
echo "Environment: $ENVIRONMENT"

if [ "$ENVIRONMENT" = "development" ]; then
    echo "Frontend: http://localhost:8501"
    echo "API: http://localhost:8000"
    echo "API Docs: http://localhost:8000/docs"
else
    echo "Frontend: https://localhost"
    echo "API: https://localhost/api"
    echo "API Docs: https://localhost/api/docs"
    echo "Monitoring: http://localhost:3000 (Grafana)"
    echo "Metrics: http://localhost:9090 (Prometheus)"
fi

echo ""
echo "📋 Useful commands:"
echo "  View logs: docker-compose -f $COMPOSE_FILE logs -f"
echo "  Stop: docker-compose -f $COMPOSE_FILE down"
echo "  Restart: docker-compose -f $COMPOSE_FILE restart"
