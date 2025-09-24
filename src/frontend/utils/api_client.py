# src/frontend/utils/api_client.py
import requests
import streamlit as st
from typing import Dict, List, Optional
import json
import os
from io import BytesIO

class APIClient:
    """Client for communicating with the FastAPI backend"""

    def __init__(self, base_url: str = None):
        if base_url is None:
            # Check if we're running in a Docker container
            if os.path.exists('/.dockerenv') or os.getenv('DOCKER_CONTAINER') == 'true':
                # In Docker, use the API service directly (server-side connection)
                self.base_url = "http://api:8000"
            else:
                # Local development - direct API connection
                self.base_url = "http://localhost:8000"
        else:
            self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/json"
        })
    
    def check_connection(self) -> bool:
        """Check if API server is available"""
        try:
            response = self.session.get(f"{self.base_url}/api/v1/health", timeout=5)
            return response.status_code == 200
        except Exception:
            return False
    
    def upload_document(self, file) -> Dict:
        """Upload a document file"""
        files = {"file": (file.name, file, file.type)}
        
        # Remove Content-Type header for file upload
        headers = {k: v for k, v in self.session.headers.items() if k != "Content-Type"}
        
        response = requests.post(
            f"{self.base_url}/api/v1/documents/upload",
            files=files,
            headers=headers,
            timeout=30
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Upload failed: {response.text}")
    
    def list_documents(self) -> Dict:
        """Get list of all documents"""
        response = self.session.get(f"{self.base_url}/api/v1/documents")
        
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Failed to list documents: {response.text}")
    
    def get_document(self, document_id: str) -> Dict:
        """Get specific document details"""
        response = self.session.get(f"{self.base_url}/api/v1/documents/{document_id}")
        
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Failed to get document: {response.text}")
    
    def delete_document(self, document_id: str) -> Dict:
        """Delete a document"""
        response = self.session.delete(f"{self.base_url}/api/v1/documents/{document_id}")
        
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Failed to delete document: {response.text}")
    
    def chat_query(self, question: str, max_results: int = 5) -> Dict:
        """Send a chat query"""
        payload = {
            "question": question,
            "max_results": max_results
        }
        
        response = self.session.post(
            f"{self.base_url}/api/v1/chat/query",
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            return response.json()
        elif response.status_code == 404:
            raise Exception("No relevant information found for your question")
        else:
            raise Exception(f"Query failed: {response.text}")
    
    def custom_search(self, question: str, search_terms: List[str], max_results: int = 5) -> Dict:
        """Send a custom search query"""
        payload = {
            "question": question,
            "search_terms": search_terms,
            "max_results": max_results
        }
        
        response = self.session.post(
            f"{self.base_url}/api/v1/chat/search",
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            return response.json()
        elif response.status_code == 404:
            raise Exception("No relevant information found for your search terms")
        else:
            raise Exception(f"Search failed: {response.text}")
    
    def get_summary(self) -> Dict:
        """Get document summary"""
        response = self.session.get(f"{self.base_url}/api/v1/chat/summary", timeout=30)
        
        if response.status_code == 200:
            return response.json()
        elif response.status_code == 404:
            raise Exception("No processed documents available for summary")
        else:
            raise Exception(f"Summary failed: {response.text}")
