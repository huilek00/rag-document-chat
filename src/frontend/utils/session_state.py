# src/frontend/utils/session_state.py
import streamlit as st
from datetime import datetime

def initialize_session_state():
    """Initialize Streamlit session state variables"""
    
    # Chat history
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    
    # Current page
    if 'current_page' not in st.session_state:
        st.session_state.current_page = "🏠 Home"
    
    # Upload status
    if 'upload_status' not in st.session_state:
        st.session_state.upload_status = {}
    
    # Selected document
    if 'selected_document' not in st.session_state:
        st.session_state.selected_document = None
    
    # Error messages
    if 'error_messages' not in st.session_state:
        st.session_state.error_messages = []
    
    # Search filters
    if 'search_filters' not in st.session_state:
        st.session_state.search_filters = {
            'max_results': 5,
            'use_custom_search': False,
            'custom_terms': []
        }

def add_to_chat_history(question: str, answer: str):
    """Add a chat exchange to history"""
    st.session_state.chat_history.append({
        'timestamp': datetime.now(),
        'question': question,
        'answer': answer
    })
    
    # Keep only last 50 exchanges
    if len(st.session_state.chat_history) > 50:
        st.session_state.chat_history = st.session_state.chat_history[-50:]

def clear_chat_history():
    """Clear chat history"""
    st.session_state.chat_history = []

def set_error_message(message: str):
    """Set an error message to display"""
    st.session_state.error_messages.append({
        'timestamp': datetime.now(),
        'message': message
    })

def clear_error_messages():
    """Clear all error messages"""
    st.session_state.error_messages = []