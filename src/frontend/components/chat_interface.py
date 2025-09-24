# src/frontend/components/chat_interface.py
import streamlit as st
from frontend.utils.session_state import add_to_chat_history
from frontend.utils.helpers import validate_search_terms, highlight_text
import time

def render_chat_interface(api_client):
    """Render the chat interface"""
    
    # Chat settings
    with st.expander("⚙️ Chat Settings", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            max_results = st.slider("Max Results", 1, 10, 5, help="Maximum number of source chunks to use")
            use_custom_search = st.checkbox("Custom Search Terms", help="Use specific search terms")
        
        with col2:
            if use_custom_search:
                custom_terms = st.text_input(
                    "Search Terms (comma-separated)",
                    placeholder="revenue, profit, financial",
                    help="Comma-separated terms to search for"
                )
            else:
                custom_terms = ""
    
    st.markdown("---")
    
    # Chat history display
    chat_container = st.container()
    
    with chat_container:
        if 'chat_history' in st.session_state and st.session_state.chat_history:
            st.subheader("💬 Chat History")
            
            # Display chat history
            for i, chat in enumerate(st.session_state.chat_history):
                with st.container():
                    # User question
                    st.markdown(f"**🙋‍♂️ You:** {chat['question']}")
                    
                    # AI response
                    st.markdown(f"**🤖 Assistant:** {chat['answer']}")
                    
                    # Sources (if available)
                    if 'sources' in chat and chat['sources']:
                        with st.expander(f"📚 Sources ({len(chat['sources'])} chunks)", expanded=False):
                            for j, source in enumerate(chat['sources'], 1):
                                st.markdown(f"**{j}. {source.get('document', 'Unknown')}**")
                                st.markdown(f"```{source.get('text', '')[:300]}...```")
                    
                    st.markdown("---")
        else:
            st.info("💭 Start a conversation by asking a question below!")
    
    # Chat input
    st.subheader("🗣️ Ask a Question")
    
    # Question input
    question = st.text_input(
        "What would you like to know?",
        placeholder="What is the main topic of the documents?",
        key="chat_input"
    )
    
    # Submit button
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        submit_button = st.button(
            "🚀 Ask Question",
            type="primary",
            disabled=not question.strip(),
            use_container_width=True
        )
    
    # Handle question submission
    if submit_button and question.strip():
        with st.spinner("🤔 Thinking..."):
            try:
                # Determine which API endpoint to use
                if use_custom_search and custom_terms:
                    search_terms = validate_search_terms(custom_terms)
                    if search_terms:
                        response = api_client.custom_search(question, search_terms, max_results)
                    else:
                        st.error("❌ Please provide valid search terms")
                        return
                else:
                    response = api_client.chat_query(question, max_results)
                
                # Display response
                st.success("✅ Got an answer!")
                
                # Show answer
                st.markdown("### 🤖 Answer:")
                st.markdown(response['answer'])
                
                # Show sources
                if response.get('sources'):
                    st.markdown("### 📚 Sources:")
                    
                    for i, source in enumerate(response['sources'], 1):
                        with st.expander(f"📄 Source {i}: {source.get('document', 'Unknown')}", expanded=False):
                            source_text = source.get('text', '')
                            
                            # Highlight search terms if available
                            if use_custom_search and custom_terms:
                                for term in validate_search_terms(custom_terms):
                                    source_text = highlight_text(source_text, term)
                            
                            st.markdown(source_text, unsafe_allow_html=True)
                            
                            if source.get('distance') is not None:
                                st.caption(f"Similarity: {1 - source['distance']:.3f}")
                
                # Show metadata
                if response.get('metadata'):
                    with st.expander("📊 Query Details", expanded=False):
                        st.json(response['metadata'])
                
                # Add to chat history
                chat_entry = {
                    'question': question,
                    'answer': response['answer'],
                    'sources': response.get('sources', []),
                    'metadata': response.get('metadata', {})
                }
                
                if 'chat_history' not in st.session_state:
                    st.session_state.chat_history = []
                
                st.session_state.chat_history.append(chat_entry)
                
                # Clear input and rerun to show new message
                st.rerun()
                
            except Exception as e:
                st.error(f"❌ Query failed: {str(e)}")
                
                # Show troubleshooting tips
                with st.expander("🔧 Troubleshooting Tips", expanded=True):
                    st.markdown("""
                    **Try these solutions:**
                    - Make sure documents are fully processed (green status)
                    - Try simpler, more direct questions
                    - Use different keywords
                    - Check if documents contain relevant information
                    - Try custom search terms related to your question
                    """)
