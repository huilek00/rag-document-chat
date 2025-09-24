# build-api.sh - Build just the API container

#!/bin/bash
echo "Building API container only..."

# Create minimal Dockerfile for API
cat > Dockerfile.api.simple << 'EOF'
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y gcc g++ curl && rm -rf /var/lib/apt/lists/*

# Copy and install only essential requirements
COPY requirements-api.txt .
RUN pip install --no-cache-dir -r requirements-api.txt

# Copy application
COPY src/ ./src/
COPY run_api.py .
COPY .env .

RUN mkdir -p uploads data

EXPOSE 8000
CMD ["python", "run_api.py"]
EOF

# Create minimal API requirements
cat > requirements-api.txt << 'EOF'
fastapi==0.116.1
uvicorn==0.35.0
pydantic==2.11.7
pydantic-settings==2.1.0
python-multipart==0.0.6
python-dotenv==1.1.1
requests==2.32.5
sqlalchemy==2.0.43
groq==0.4.1
chromadb==1.0.21
sentence-transformers==5.1.0
PyPDF2==3.0.1
EOF

# Build and run API
echo "Building API Docker image..."
docker build -f Dockerfile.api.simple -t rag-api .

echo "Running API container..."
docker run -d \
    --name rag-api \
    -p 8000:8000 \
    -v $(pwd)/uploads:/app/uploads \
    -v $(pwd)/data:/app/data \
    -e GROQ_API_KEY=${GROQ_API_KEY} \
    rag-api

echo "API running at http://localhost:8000"