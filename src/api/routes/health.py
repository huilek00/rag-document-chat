# src/api/routes/health.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime
import sys
import os

from api.database.connection import get_database_session
from api.models.responses import HealthResponse

router = APIRouter()

@router.get("/health", response_model=HealthResponse)
async def health_check(db: Session = Depends(get_database_session)):
    """Health check endpoint"""
    components = {}
    
    # Check database connection
    try:
        db.execute("SELECT 1")
        components["database"] = "healthy"
    except Exception as e:
        components["database"] = f"unhealthy: {str(e)}"
    
    # Check file system
    try:
        os.makedirs("uploads", exist_ok=True)
        components["filesystem"] = "healthy"
    except Exception as e:
        components["filesystem"] = f"unhealthy: {str(e)}"
    
    # Check dependencies
    try:
        import chromadb
        import sentence_transformers
        components["dependencies"] = "healthy"
    except ImportError as e:
        components["dependencies"] = f"unhealthy: {str(e)}"
    
    # Overall status
    status = "healthy" if all("healthy" in v for v in components.values()) else "unhealthy"
    
    return HealthResponse(
        status=status,
        timestamp=datetime.utcnow(),
        version="1.0.0",
        components=components
    )

@router.get("/status")
async def detailed_status():
    """Detailed system status"""
    return {
        "python_version": sys.version,
        "platform": sys.platform,
        "working_directory": os.getcwd(),
        "environment_variables": {
            "GROQ_API_KEY": "***" if os.getenv("GROQ_API_KEY") else "not_set",
            "DATABASE_URL": os.getenv("DATABASE_URL", "default"),
        }
    }


