# src/frontend/components/results_display.py
import streamlit as st
import pandas as pd
from frontend.utils.helpers import format_datetime, get_status_emoji

def render_search_results(results, query=""):
    """Render search results in a beautiful format"""
    
    if not results:
        st.info("No results found")
        return
    
    st.markdown(f"**Found {len(results)} relevant chunks:**")
    
    for i, result in enumerate(results, 1):
        with st.container():
            col1, col2 = st.columns([3, 1])
            
            with col1:
                # Document name and relevance
                doc_name = result.get('document', 'Unknown Document')
                distance = result.get('distance', 0)
                similarity = 1 - distance if distance is not None else 0
                
                st.markdown(f"**{i}. 📄 {doc_name}**")
                st.progress(similarity, text=f"Relevance: {similarity:.1%}")
                
                # Content preview
                content = result.get('text', '')
                if len(content) > 300:
                    content = content[:300] + "..."
                
                st.markdown(f"```\n{content}\n```")
            
            with col2:
                # Action buttons
                if st.button(f"📋 Copy", key=f"copy_{i}"):
                    st.code(result.get('full_text', result.get('text', '')))
                
                if st.button(f"🔍 Details", key=f"details_{i}"):
                    st.json(result)
            
            st.markdown("---")

def render_document_stats(documents):
    """Render document statistics"""
    
    if not documents:
        return
    
    # Create DataFrame for analysis
    df = pd.DataFrame(documents)
    
    # Status distribution
    status_counts = df['status'].value_counts()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Documents", len(documents))
    
    with col2:
        completed = status_counts.get('completed', 0)
        st.metric("Completed", completed)
    
    with col3:
        processing = status_counts.get('processing', 0) + status_counts.get('pending', 0)
        st.metric("Processing", processing)
    
    # Status breakdown
    if len(status_counts) > 1:
        st.subheader("📊 Status Distribution")
        
        # Create a nice chart
        chart_data = pd.DataFrame({
            'Status': status_counts.index,
            'Count': status_counts.values,
            'Emoji': [get_status_emoji(status) for status in status_counts.index]
        })
        
        for _, row in chart_data.iterrows():
            st.markdown(f"{row['Emoji']} **{row['Status']}**: {row['Count']} documents")

def render_chat_analytics(chat_history):
    """Render chat analytics"""
    
    if not chat_history:
        st.info("No chat history available")
        return
    
    st.subheader("💬 Chat Analytics")
    
    # Basic stats
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Queries", len(chat_history))
    
    with col2:
        avg_sources = sum(len(chat.get('sources', [])) for chat in chat_history) / len(chat_history)
        st.metric("Avg Sources", f"{avg_sources:.1f}")
    
    with col3:
        # Most recent query time
        if chat_history:
            last_query = chat_history[-1].get('timestamp', 'Unknown')
            st.metric("Last Query", format_datetime(str(last_query)) if last_query != 'Unknown' else 'Unknown')
    
    # Recent queries
    st.subheader("🔍 Recent Questions")
    
    for i, chat in enumerate(chat_history[-5:], 1):  # Show last 5
        with st.expander(f"{i}. {chat['question'][:50]}..."):
            st.markdown(f"**Question:** {chat['question']}")
            st.markdown(f"**Answer:** {chat['answer'][:200]}...")
            
            if chat.get('sources'):
                st.markdown(f"**Sources Used:** {len(chat['sources'])}")
                for j, source in enumerate(chat['sources'][:3], 1):  # Show first 3 sources
                    st.markdown(f"- {source.get('document', 'Unknown')}")

def render_processing_status(document):
    """Render document processing status with progress"""
    
    status = document.get('status', 'unknown')
    
    if status == 'pending':
        st.info("⏳ Document is queued for processing...")
        st.progress(0.1)
    
    elif status == 'processing':
        st.info("🔄 Document is being processed...")
        st.progress(0.5)
    
    elif status == 'completed':
        st.success("✅ Document processed successfully!")
        st.progress(1.0)
        
        chunks = document.get('chunk_count', 0)
        if chunks:
            st.info(f"📄 Created {chunks} searchable chunks")
    
    elif status == 'failed':
        st.error("❌ Document processing failed")
        st.progress(0.0)
        
        with st.expander("🔧 Troubleshooting"):
            st.markdown("""
            **Possible issues:**
            - File might be corrupted or unreadable
            - File format not fully supported
            - File too large or complex
            - Temporary server issue
            
            **Try:**
            - Re-upload the document
            - Convert to a different format (PDF recommended)
            - Check file size (under 50MB recommended)
            """)
    
    else:
        st.warning(f"⚠️ Unknown status: {status}")