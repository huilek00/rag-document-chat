# run_full_stack.py - Start both API and Frontend
"""
Start both API server and Streamlit frontend
"""
from dotenv import load_dotenv
import os

# Load env vars before starting subprocesses
load_dotenv()

import subprocess
import sys
import time
import threading
from pathlib import Path

def run_api():
    """Run the API server"""
    print("🔧 Starting API server...")
    try:
        subprocess.run([sys.executable, "run_api.py"])
    except KeyboardInterrupt:
        print("\n🛑 API server stopped")

def run_frontend():
    """Run the frontend"""
    print("🎨 Starting frontend...")
    time.sleep(5)  # Wait for API to start
    
    src_path = str(Path(__file__).parent / "src")
    if src_path not in sys.path:
        sys.path.append(src_path)
    
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run",
            "src/frontend/app.py",
            "--server.port=8501",
            "--server.headless=true"
        ])
    except KeyboardInterrupt:
        print("\n🛑 Frontend stopped")

def main():
    print("🚀 Starting Full RAG Document Chat System")
    print("=" * 50)
    print("🔧 API Server: http://localhost:8000")
    print("🎨 Frontend: http://localhost:8501")
    print("📚 API Docs: http://localhost:8000/docs")
    print("=" * 50)
    print("🛑 Press Ctrl+C to stop both services")
    print()
    
    try:
        # Start API in a separate thread
        api_thread = threading.Thread(target=run_api, daemon=True)
        api_thread.start()
        
        # Start frontend in main thread
        run_frontend()
        
    except KeyboardInterrupt:
        print("\n👋 Shutting down all services...")

if __name__ == "__main__":
    main()


