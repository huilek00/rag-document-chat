#!/bin/bash
# build-fast.sh - Fast build script for development

echo "🚀 Building optimized RAG Document Chat..."

# Enable Docker BuildKit for faster builds
export DOCKER_BUILDKIT=1
export COMPOSE_DOCKER_CLI_BUILD=1

# Stop existing containers
echo "🛑 Stopping existing containers..."
docker-compose -f docker-compose.fast.yml down

# Build with cache and parallel processing
echo "🔨 Building containers..."
docker-compose -f docker-compose.fast.yml build --parallel

# Start services
echo "▶️  Starting services..."
docker-compose -f docker-compose.fast.yml up -d

echo "✅ Build complete!"
echo "📱 Frontend: http://localhost:8501"
echo "🔧 API: http://localhost:8000"
echo "🌐 Nginx: http://localhost:80"

# Show status
docker-compose -f docker-compose.fast.yml ps