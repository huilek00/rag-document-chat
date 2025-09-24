# src/frontend/utils/helpers.py
import streamlit as st
from datetime import datetime, timedelta
import re

def format_file_size(size_bytes: int) -> str:
    """Convert bytes to human readable format"""
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f} {size_names[i]}"

def format_datetime(dt_string: str) -> str:
    """Format datetime string for display"""
    try:
        dt = datetime.fromisoformat(dt_string.replace('Z', '+00:00'))
        now = datetime.now(dt.tzinfo)
        
        # If within last day, show relative time
        if now - dt < timedelta(days=1):
            diff = now - dt
            if diff < timedelta(hours=1):
                minutes = int(diff.total_seconds() / 60)
                return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
            else:
                hours = int(diff.total_seconds() / 3600)
                return f"{hours} hour{'s' if hours != 1 else ''} ago"
        
        # Otherwise show date and time
        return dt.strftime("%Y-%m-%d %H:%M")
    except:
        return dt_string

def get_status_color(status: str) -> str:
    """Get color for document status"""
    colors = {
        'completed': '#28a745',
        'processing': '#ffc107', 
        'pending': '#6c757d',
        'failed': '#dc3545'
    }
    return colors.get(status, '#6c757d')

def get_status_emoji(status: str) -> str:
    """Get emoji for document status"""
    emojis = {
        'completed': '✅',
        'processing': '🔄', 
        'pending': '⏳',
        'failed': '❌'
    }
    return emojis.get(status, '❓')

def validate_search_terms(terms: str) -> list:
    """Validate and clean search terms"""
    if not terms:
        return []
    
    # Split by comma and clean
    terms_list = [term.strip() for term in terms.split(',')]
    terms_list = [term for term in terms_list if term and len(term) > 1]
    
    return terms_list[:10]  # Limit to 10 terms

def highlight_text(text: str, query: str) -> str:
    """Highlight search terms in text"""
    if not query:
        return text
    
    # Simple highlighting - escape HTML and highlight
    import html
    text = html.escape(text)
    
    # Case insensitive highlighting
    pattern = re.compile(re.escape(query), re.IGNORECASE)
    return pattern.sub(f'<mark>{query}</mark>', text)