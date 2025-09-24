# src/frontend/components/sidebar.py
import streamlit as st

def render_sidebar(api_client):
    """Render the navigation sidebar"""
    
    with st.sidebar:
        st.title("📚 RAG Chat")
        st.markdown("---")
        
        # Navigation
        pages = [
            "🏠 Home",
            "📄 Documents", 
            "💬 Chat"
            # "📊 Analytics"
        ]
        
        page = st.radio("Navigation", pages, key="navigation")
        
        st.markdown("---")
        
        # API Status
        st.subheader("🔗 System Status")
        
        if api_client.check_connection():
            st.success("✅ API Connected")
        else:
            st.error("❌ API Disconnected")
        
        # Quick stats
        try:
            docs = api_client.list_documents()
            total_docs = len(docs.get('documents', []))
            st.metric("Documents", total_docs)
        except:
            st.metric("Documents", "Error")
        
        st.markdown("---")
        
        # Quick actions
        st.subheader("⚡ Quick Actions")
        
        if st.button("🔄 Refresh Data", help="Refresh document list"):
            st.rerun()
        
        if st.button("🗑️ Clear Chat", help="Clear chat history"):
            if 'chat_history' in st.session_state:
                st.session_state.chat_history = []
            st.success("Chat history cleared!")
        
        # Settings
        with st.expander("⚙️ Settings"):
            st.session_state.search_filters['max_results'] = st.slider(
                "Max Search Results", 1, 20, 5
            )
            
            st.session_state.search_filters['use_custom_search'] = st.checkbox(
                "Enable Custom Search", 
                help="Use custom search terms for better results"
            )
    
    return page