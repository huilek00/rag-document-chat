# src/frontend/components/document_manager.py
import streamlit as st
from frontend.utils.helpers import format_file_size, format_datetime, get_status_color, get_status_emoji

def render_document_manager(api_client):
    """Render the document management interface"""
    
    st.subheader("📋 Your Documents")
    
    try:
        docs_data = api_client.list_documents()
        documents = docs_data.get('documents', [])
        
        if not documents:
            st.info("📄 No documents uploaded yet. Upload your first document above!")
            return
        
        # Filter options
        col1, col2, col3 = st.columns([2, 2, 1])
        
        with col1:
            status_filter = st.selectbox(
                "Filter by Status",
                ["All", "completed", "processing", "pending", "failed"],
                key="status_filter"
            )
        
        with col2:
            sort_by = st.selectbox(
                "Sort by",
                ["Upload Date (Newest)", "Upload Date (Oldest)", "Name", "Size"],
                key="sort_filter"
            )
        
        with col3:
            st.write("")  # Spacer
            st.write("")  # Spacer
            refresh_btn = st.button("🔄 Refresh", help="Refresh document list")
        
        # Apply filters
        filtered_docs = documents
        
        if status_filter != "All":
            filtered_docs = [d for d in filtered_docs if d['status'] == status_filter]
        
        # Apply sorting
        if sort_by == "Upload Date (Newest)":
            filtered_docs.sort(key=lambda x: x['upload_date'], reverse=True)
        elif sort_by == "Upload Date (Oldest)":
            filtered_docs.sort(key=lambda x: x['upload_date'])
        elif sort_by == "Name":
            filtered_docs.sort(key=lambda x: x['original_name'])
        elif sort_by == "Size":
            filtered_docs.sort(key=lambda x: x['file_size'], reverse=True)
        
        st.markdown(f"**Showing {len(filtered_docs)} of {len(documents)} documents**")
        
        # Document cards
        for doc in filtered_docs:
            with st.container():
                col_info, col_actions = st.columns([4, 1])
                
                with col_info:
                    # Document header
                    status_emoji = get_status_emoji(doc['status'])
                    st.markdown(f"**{status_emoji} {doc['original_name']}**")
                    
                    # Document details
                    col_a, col_b, col_c = st.columns(3)
                    
                    with col_a:
                        st.caption(f"📅 Uploaded: {format_datetime(doc['upload_date'])}")
                    
                    with col_b:
                        st.caption(f"📊 Size: {format_file_size(doc['file_size'])}")
                    
                    with col_c:
                        if doc['status'] == 'completed':
                            st.caption(f"📄 Chunks: {doc['chunk_count']}")
                        else:
                            st.caption(f"Status: {doc['status']}")
                
                with col_actions:
                    # Action buttons
                    # if doc['status'] == 'completed':
                    #     if st.button("💬 Chat", key=f"chat_{doc['id']}", help="Chat with this document"):
                    #         st.session_state.selected_document = doc['id']
                    #         st.session_state.current_page = "💬 Chat"
                    #         st.rerun()
                    
                    if st.button("🗑️ Delete", key=f"delete_{doc['id']}", help="Delete this document"):
                        if st.session_state.get(f"confirm_delete_{doc['id']}", False):
                            # Actually delete
                            try:
                                result = api_client.delete_document(doc['id'])
                                st.success(f"✅ Deleted {doc['original_name']}")
                                st.rerun()
                            except Exception as e:
                                st.error(f"❌ Delete failed: {str(e)}")
                        else:
                            # Show confirmation
                            st.session_state[f"confirm_delete_{doc['id']}"] = True
                            st.warning("⚠️ Click delete again to confirm")
                
                # Status progress bar for processing documents
                if doc['status'] == 'processing':
                    st.progress(0.5, text="Processing document...")
                elif doc['status'] == 'pending':
                    st.progress(0.1, text="Queued for processing...")
                
                st.markdown("---")
                
    except Exception as e:
        st.error(f"❌ Failed to load documents: {str(e)}")