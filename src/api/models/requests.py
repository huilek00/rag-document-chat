# src/api/models/requests.py
from pydantic import BaseModel, Field, validator
from typing import List, Optional
from datetime import datetime

class ChatQueryRequest(BaseModel):
    """Request model for chat queries"""
    question: str = Field(..., min_length=1, max_length=1000, description="User question")
    max_results: Optional[int] = Field(default=5, ge=1, le=20, description="Maximum search results")
    
    @validator('question')
    def validate_question(cls, v):
        if not v.strip():
            raise ValueError('Question cannot be empty')
        return v.strip()

class CustomSearchRequest(BaseModel):
    """Request model for custom search queries"""
    question: str = Field(..., min_length=1, max_length=1000, description="User question")
    search_terms: List[str] = Field(..., min_items=1, max_items=10, description="Custom search terms")
    max_results: Optional[int] = Field(default=5, ge=1, le=20, description="Maximum search results")
    
    @validator('search_terms')
    def validate_search_terms(cls, v):
        # Remove empty terms and duplicates
        terms = list(set([term.strip() for term in v if term.strip()]))
        if not terms:
            raise ValueError('At least one valid search term is required')
        return terms

class DocumentReprocessRequest(BaseModel):
    """Request model for reprocessing documents"""
    document_ids: Optional[List[str]] = Field(default=None, description="Specific document IDs to reprocess")
    force: Optional[bool] = Field(default=False, description="Force reprocessing even if already processed")

