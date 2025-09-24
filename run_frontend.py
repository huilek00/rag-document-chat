# run_frontend.py - Frontend startup script
"""
RAG Document Chat Frontend Startup Script
"""
import subprocess
import sys
import os
from pathlib import Path
import time

def check_api_running():
    """Check if the API server is running"""
    import requests
    try:
        # In Docker, API is available at 'api:8000' instead of 'localhost:8000'
        api_url = os.getenv("API_BASE_URL", "http://localhost:8000")
        if not api_url.endswith("/api/v1/health"):
            api_url = api_url.rstrip("/") + "/api/v1/health"

        response = requests.get(api_url, timeout=5)
        return response.status_code == 200
    except:
        return False

def is_running_in_container():
    """Check if we're running inside a Docker container"""
    return os.path.exists('/.dockerenv') or os.getenv('DOCKER_CONTAINER') == 'true'

def main():
    print("🎨 Starting RAG Document Chat Frontend...")
    
    # Check if API is running
    api_url = os.getenv("API_BASE_URL", "http://localhost:8000")
    if not check_api_running():
        print(f"⚠️  Warning: API server not detected at {api_url}")

        # In containers, don't prompt for input - just proceed
        if is_running_in_container():
            print("   Running in container - starting frontend anyway...")
            print("   Frontend will start, but functionality may be limited until API is ready.")
        else:
            print("   Make sure to run: python run_api.py")
            print("   The frontend will still start, but functionality will be limited.")
            print()

            response = input("Continue anyway? (y/N): ")
            if response.lower() != 'y':
                print("Exiting...")
                return
    else:
        print(f"✅ API server detected and running at {api_url}")
    
    print("🚀 Starting Streamlit frontend...")
    print("📱 Frontend will be available at: http://localhost:8501")
    print("🛑 Press Ctrl+C to stop")
    print()
    
    # Add src to Python path
    src_path = str(Path(__file__).parent / "src")
    if src_path not in sys.path:
        sys.path.append(src_path)
    
    try:
        # Start Streamlit
        subprocess.run([
            sys.executable, "-m", "streamlit", "run",
            "src/frontend/app.py",
            "--server.port=8501",
            "--server.headless=true",
            "--server.fileWatcherType=none",
            "--browser.gatherUsageStats=false"
        ])
    except KeyboardInterrupt:
        print("\n👋 Frontend stopped")
    except Exception as e:
        print(f"❌ Error starting frontend: {e}")

if __name__ == "__main__":
    main()