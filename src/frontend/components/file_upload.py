# src/frontend/components/file_upload.py
import streamlit as st

def render_file_upload(api_client):
    """Render the file upload component"""
    
    st.subheader("📤 Upload New Document")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        uploaded_file = st.file_uploader(
            "Choose a document",
            type=['pdf', 'txt', 'docx'],
            help="Supported formats: PDF, TXT, DOCX (Max 50MB)"
        )
    
    with col2:
        upload_button = st.button(
            "📤 Upload",
            type="primary",
            disabled=uploaded_file is None,
            help="Upload and process the document"
        )
    
    # Upload handling
    if upload_button and uploaded_file:
        with st.spinner(f"Uploading {uploaded_file.name}..."):
            try:
                result = api_client.upload_document(uploaded_file)
                
                st.success(f"✅ Upload successful!")
                
                # Show upload details
                col_a, col_b = st.columns(2)
                with col_a:
                    st.info(f"**File:** {result['original_name']}")
                    st.info(f"**Size:** {result['file_size']:,} bytes")
                with col_b:
                    st.info(f"**Status:** {result['status']}")
                    st.info(f"**ID:** {result['document_id'][:8]}...")
                
                st.info("🔄 Document processing will begin in the background")
                
                # Auto-refresh after upload
                st.rerun()
                
            except Exception as e:
                st.error(f"❌ Upload failed: {str(e)}")