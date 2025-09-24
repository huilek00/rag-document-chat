# build-frontend.sh - Build just the frontend container

#!/bin/bash
echo "Building Frontend container only..."

# Create minimal Dockerfile for Frontend
cat > Dockerfile.frontend.simple << 'EOF'
FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*

# Install only frontend requirements
RUN pip install --no-cache-dir streamlit==1.49.1 requests==2.32.5 pandas==2.3.2

# Copy application
COPY src/ ./src/
COPY run_frontend.py .

EXPOSE 8501
CMD ["python", "run_frontend.py"]
EOF

# Build and run Frontend
echo "Building Frontend Docker image..."
docker build -f Dockerfile.frontend.simple -t rag-frontend .

echo "Running Frontend container..."
docker run -d \
    --name rag-frontend \
    -p 8501:8501 \
    --link rag-api:api \
    -e API_BASE_URL=http://api:8000 \
    rag-frontend

echo "Frontend running at http://localhost:8501"