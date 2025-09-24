# test_frontend.py - Basic frontend tests
"""
Basic tests for the frontend components
"""
import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

def test_imports():
    """Test that all frontend modules can be imported"""
    
    try:
        from frontend.utils.api_client import APIClient
        print("✅ APIClient import successful")
        
        from frontend.utils.session_state import initialize_session_state
        print("✅ Session state utilities import successful")
        
        from frontend.utils.helpers import format_file_size
        print("✅ Helper functions import successful")
        
        from frontend.styles.theme import apply_custom_css
        print("✅ Theme utilities import successful")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def test_api_client():
    """Test API client functionality"""
    
    try:
        from frontend.utils.api_client import APIClient
        
        client = APIClient()
        
        # Test connection (will fail if API not running, which is expected)
        connection_status = client.check_connection()
        if connection_status:
            print("✅ API connection successful")
        else:
            print("⚠️  API not running (expected if not started)")
        
        return True
        
    except Exception as e:
        print(f"❌ API client test error: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Testing Frontend Components")
    print("=" * 35)
    
    all_passed = True
    
    if not test_imports():
        all_passed = False
    
    if not test_api_client():
        all_passed = False
    
    if all_passed:
        print("\n🎉 All tests passed!")
        print("Frontend is ready to run!")
    else:
        print("\n❌ Some tests failed")
        print("Check the setup and try again")