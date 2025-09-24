# src/api/database/models.py
from sqlalchemy import Column, String, Integer, DateTime, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid

Base = declarative_base()

class Document(Base):
    """Document metadata model"""
    __tablename__ = "documents"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    filename = Column(String(255), nullable=False, index=True)
    original_name = Column(String(255), nullable=False)
    file_size = Column(Integer, nullable=False)
    upload_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    processed_date = Column(DateTime, nullable=True)
    status = Column(String(50), default="pending", nullable=False, index=True)
    chunk_count = Column(Integer, default=0, nullable=False)
    
    # Relationship to chunks
    chunks = relationship("DocumentChunk", back_populates="document", cascade="all, delete-orphan")
    
    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            "id": self.id,
            "filename": self.filename,
            "original_name": self.original_name,
            "file_size": self.file_size,
            "upload_date": self.upload_date,
            "processed_date": self.processed_date,
            "status": self.status,
            "chunk_count": self.chunk_count
        }

class DocumentChunk(Base):
    """Document chunk model for better querying"""
    __tablename__ = "document_chunks"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    document_id = Column(String, ForeignKey("documents.id"), nullable=False, index=True)
    chunk_index = Column(Integer, nullable=False)
    text_content = Column(Text, nullable=False)
    chunk_length = Column(Integer, nullable=False)
    embedding_id = Column(String(255), nullable=True, index=True)  # ChromaDB ID
    
    # Relationship to document
    document = relationship("Document", back_populates="chunks")
    
    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            "id": self.id,
            "document_id": self.document_id,
            "chunk_index": self.chunk_index,
            "text_content": self.text_content,
            "chunk_length": self.chunk_length,
            "embedding_id": self.embedding_id
        }

