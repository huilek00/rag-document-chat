# src/api/models/responses.py
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

class DocumentStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class DocumentInfo(BaseModel):
    """Document information model"""
    id: str = Field(..., description="Document ID")
    filename: str = Field(..., description="Document filename")
    original_name: str = Field(..., description="Original filename")
    file_size: int = Field(..., description="File size in bytes")
    upload_date: datetime = Field(..., description="Upload timestamp")
    processed_date: Optional[datetime] = Field(default=None, description="Processing completion timestamp")
    status: DocumentStatus = Field(..., description="Processing status")
    chunk_count: int = Field(default=0, description="Number of chunks created")

class SearchResult(BaseModel):
    """Search result model"""
    id: str = Field(..., description="Chunk ID")
    document: str = Field(..., description="Source document name")
    text: str = Field(..., description="Text preview")
    full_text: Optional[str] = Field(default=None, description="Full text content")
    distance: Optional[float] = Field(default=None, description="Similarity distance")

class ChatResponse(BaseModel):
    """Chat query response model"""
    question: str = Field(..., description="Original question")
    answer: str = Field(..., description="Generated answer")
    sources: List[SearchResult] = Field(..., description="Source chunks used")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    processing_time: Optional[float] = Field(default=None, description="Processing time in seconds")

class DocumentUploadResponse(BaseModel):
    """Document upload response model"""
    document_id: str = Field(..., description="Generated document ID")
    filename: str = Field(..., description="Stored filename")
    original_name: str = Field(..., description="Original filename")
    file_size: int = Field(..., description="File size in bytes")
    status: DocumentStatus = Field(..., description="Initial status")
    message: str = Field(..., description="Success message")

class DocumentListResponse(BaseModel):
    """Document list response model"""
    documents: List[DocumentInfo] = Field(..., description="List of documents")
    total: int = Field(..., description="Total number of documents")
    
class HealthResponse(BaseModel):
    """Health check response model"""
    status: str = Field(..., description="Service status")
    timestamp: datetime = Field(..., description="Check timestamp")
    version: str = Field(..., description="API version")
    components: Dict[str, str] = Field(..., description="Component status")

class ErrorResponse(BaseModel):
    """Error response model"""
    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Error message")
    details: Optional[Dict[str, Any]] = Field(default=None, description="Additional error details")
    timestamp: datetime = Field(default_factory=datetime.now, description="Error timestamp")

class SummaryResponse(BaseModel):
    """Document summary response model"""
    summary: str = Field(..., description="Generated summary")
    document_count: int = Field(..., description="Number of documents summarized")
    documents: List[str] = Field(..., description="List of document names")
    processing_time: Optional[float] = Field(default=None, description="Processing time in seconds")