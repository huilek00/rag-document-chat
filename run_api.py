# run_api.py - Main startup script
"""
RAG Document Chat API Startup Script
"""
import uvicorn
import sys
import os
from pathlib import Path
from dotenv import load_dotenv

# Add src to Python path
sys.path.append(str(Path(__file__).parent / "src"))

# Load environment variables
load_dotenv()

if __name__ == "__main__":
    # Check environment
    if not os.getenv("GROQ_API_KEY"):
        print("❌ GROQ_API_KEY not found in environment!")
        print("Please create a .env file with your Groq API key.")
        sys.exit(1)
    
    print("🚀 Starting RAG Document Chat API...")
    print("📝 API Documentation: http://localhost:8000/docs")
    print("🔍 Alternative docs: http://localhost:8000/redoc")
    print("❤️  Health check: http://localhost:8000/api/v1/health")
    
    uvicorn.run(
        "api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # Enable auto-reload for development
        log_level="info"
    )


