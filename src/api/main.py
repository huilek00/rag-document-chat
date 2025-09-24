# src/api/main.py
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import uvicorn
import os
import sys
from pathlib import Path

# Add src directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from api.routes import documents, chat, health
from api.database.connection import get_database_session, create_tables
from core.rag_system import RAGSystem
from config import settings

# Global RAG system instance
rag_system = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle application startup and shutdown"""
    global rag_system
    
    # Startup
    print("🚀 Starting RAG Document Chat API...")
    
    # Initialize database
    create_tables()
    
    # Initialize RAG system
    try:
        rag_system = RAGSystem()
        print("✅ RAG System initialized")
    except Exception as e:
        print(f"❌ Failed to initialize RAG system: {e}")
        rag_system = None
    
    # Create uploads directory
    os.makedirs("uploads", exist_ok=True)
    
    yield
    
    # Shutdown
    print("🛑 Shutting down RAG Document Chat API...")

# Create FastAPI app
app = FastAPI(
    title="RAG Document Chat API",
    description="Intelligent document analysis system with RAG-powered chat capabilities",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)

# Mount static files for uploaded documents (if needed for serving)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Dependency to get RAG system
async def get_rag_system():
    """Dependency to provide RAG system instance"""
    if rag_system is None:
        raise HTTPException(
            status_code=503, 
            detail="RAG system not initialized. Please check server logs."
        )
    return rag_system

# Include routers
app.include_router(health.router, prefix="/api/v1", tags=["health"])
app.include_router(
    documents.router, 
    prefix="/api/v1/documents", 
    tags=["documents"],
    dependencies=[Depends(get_rag_system)]
)
app.include_router(
    chat.router, 
    prefix="/api/v1/chat", 
    tags=["chat"],
    dependencies=[Depends(get_rag_system)]
)

@app.get("/")
async def root():
    """API root endpoint"""
    return {
        "message": "RAG Document Chat API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/v1/health"
    }

@app.get("/api/v1")
async def api_info():
    """API information endpoint"""
    return {
        "title": "RAG Document Chat API",
        "version": "1.0.0",
        "endpoints": {
            "documents": "/api/v1/documents",
            "chat": "/api/v1/chat",
            "health": "/api/v1/health"
        }
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="info"
    )