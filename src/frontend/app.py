# src/frontend/app.py
import streamlit as st
import sys
from pathlib import Path

# Add src to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from frontend.utils.api_client import APIClient
from frontend.utils.session_state import initialize_session_state
from frontend.components.sidebar import render_sidebar
from frontend.components.chat_interface import render_chat_interface
from frontend.components.file_upload import render_file_upload
from frontend.components.document_manager import render_document_manager
from frontend.styles.theme import apply_custom_css

# Page configuration
st.set_page_config(
    page_title="RAG Document Chat",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply custom styling
apply_custom_css()

# Initialize session state
initialize_session_state()

def main():
    """Main application logic"""
    
    # Initialize API client
    if 'api_client' not in st.session_state:
        st.session_state.api_client = APIClient()
    
    api_client = st.session_state.api_client
    
    # Check API connection
    if not api_client.check_connection():
        st.error(f"🔌 Cannot connect to API server. Make sure it's running at {api_client.base_url}")
        if "localhost:8000" in api_client.base_url:
            st.info("Run: `python run_api.py` in another terminal")
        else:
            st.info("Check that all Docker containers are running: `docker-compose ps`")
        st.stop()
    
    # Render sidebar
    page = render_sidebar(api_client)
    
    # Main content area
    if page == "🏠 Home":
        render_home_page(api_client)
    elif page == "📄 Documents":
        render_documents_page(api_client)
    elif page == "💬 Chat":
        render_chat_page(api_client)
    # elif page == "📊 Analytics":
    #     render_analytics_page(api_client)

def render_home_page(api_client):
    """Render the home/welcome page"""
    
    st.title("🤖 RAG Document Chat System")
    st.markdown("---")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("""
        ### Welcome to your intelligent document analysis system!
        
        This application allows you to:
        - 📤 **Upload documents** (PDF, TXT, DOCX)
        - 🤖 **Ask questions** about your documents
        - 🔍 **Search** for specific information
        
        Get started by uploading your first document or explore existing ones.
        """)
        
        # Quick stats
        try:
            docs = api_client.list_documents()
            total_docs = len(docs.get('documents', []))
            completed_docs = len([d for d in docs.get('documents', []) if d['status'] == 'completed'])
            
            col_a, col_b, col_c = st.columns(3)
            with col_a:
                st.metric("📄 Total Documents", total_docs)
            with col_b:
                st.metric("✅ Processed", completed_docs)
            with col_c:
                st.metric("🔄 Processing", total_docs - completed_docs)
                
        except Exception as e:
            st.warning("Unable to load document statistics")
    
    with col2:
        st.markdown("### Quick Upload")
        
        # Quick file upload
        uploaded_file = st.file_uploader(
            "Drop a document here",
            type=['pdf', 'txt', 'docx'],
            help="Upload a document to get started"
        )
        
        if uploaded_file:
            if st.button("📤 Upload Document", type="primary"):
                with st.spinner("Uploading document..."):
                    try:
                        result = api_client.upload_document(uploaded_file)
                        st.success(f"✅ Document uploaded: {result['original_name']}")
                        st.info("Processing will begin in the background")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Upload failed: {str(e)}")

def render_documents_page(api_client):
    """Render the documents management page"""
    
    st.title("📄 Document Management")
    st.markdown("---")
    
    # Document upload section
    render_file_upload(api_client)
    
    st.markdown("---")
    
    # Document list
    render_document_manager(api_client)

def render_chat_page(api_client):
    """Render the chat interface page"""
    
    st.title("💬 Chat with Your Documents")
    st.markdown("---")
    
    # Check if documents are available
    try:
        docs = api_client.list_documents()
        completed_docs = [d for d in docs.get('documents', []) if d['status'] == 'completed']
        
        if not completed_docs:
            st.warning("📄 No processed documents available for chat.")
            st.info("Upload and process some documents first on the Documents page.")
            return
            
    except Exception as e:
        st.error("❌ Unable to check document status")
        return
    
    # Render chat interface
    render_chat_interface(api_client)

# def render_analytics_page(api_client):
#     """Render the analytics/insights page"""
    
#     st.title("📊 Analytics & Insights")
#     st.markdown("---")
    
#     try:
#         # Get document summary
#         summary_data = api_client.get_summary()
        
#         col1, col2 = st.columns([2, 1])
        
#         with col1:
#             st.subheader("📋 Document Summary")
#             st.write(summary_data.get('summary', 'No summary available'))
            
#         with col2:
#             st.subheader("📈 Statistics")
#             st.metric("Documents", summary_data.get('document_count', 0))
#             st.metric("Processing Time", f"{summary_data.get('processing_time', 0):.2f}s")
        
#         # Document list
#         if summary_data.get('documents'):
#             st.subheader("📚 Analyzed Documents")
#             for doc in summary_data['documents']:
#                 st.markdown(f"- {doc}")
                
#         # Chat history (if available in session state)
#         if 'chat_history' in st.session_state and st.session_state.chat_history:
#             st.subheader("💬 Recent Queries")
            
#             # Show last 5 queries
#             recent_queries = st.session_state.chat_history[-5:]
#             for i, (question, _) in enumerate(recent_queries, 1):
#                 st.markdown(f"{i}. {question}")
    
#     except Exception as e:
#         st.error(f"❌ Unable to load analytics: {str(e)}")

if __name__ == "__main__":
    main()