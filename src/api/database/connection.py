# src/api/database/connection.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
from config import settings
from .models import Base
import os

# Create engine based on database URL
if "sqlite" in settings.DATABASE_URL:
    # SQLite configuration
    engine = create_engine(
        settings.DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
        echo=settings.DEBUG  # Log SQL queries in debug mode
    )
else:
    # PostgreSQL or other database configuration
    engine = create_engine(
        settings.DATABASE_URL,
        echo=settings.DEBUG
    )

# Create sessionmaker
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def create_tables():
    """Create all database tables"""
    try:
        Base.metadata.create_all(bind=engine)
        print("✅ Database tables created successfully")
    except Exception as e:
        print(f"❌ Error creating database tables: {e}")
        raise

def get_database_session() -> Session:
    """Dependency to get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Database utility functions
class DatabaseManager:
    """Database operations manager"""
    
    @staticmethod
    def create_document(db: Session, filename: str, original_name: str, file_size: int) -> str:
        """Create a new document record"""
        from .models import Document
        
        document = Document(
            filename=filename,
            original_name=original_name,
            file_size=file_size
        )
        
        db.add(document)
        db.commit()
        db.refresh(document)
        
        return document.id
    
    @staticmethod
    def get_document(db: Session, document_id: str):
        """Get document by ID"""
        from .models import Document
        return db.query(Document).filter(Document.id == document_id).first()
    
    @staticmethod
    def get_all_documents(db: Session, skip: int = 0, limit: int = 100):
        """Get all documents with pagination"""
        from .models import Document
        return db.query(Document).offset(skip).limit(limit).all()
    
    @staticmethod
    def update_document_status(db: Session, document_id: str, status: str, chunk_count: int = None):
        """Update document processing status"""
        from .models import Document
        from datetime import datetime
        
        document = db.query(Document).filter(Document.id == document_id).first()
        if document:
            document.status = status
            if status == "completed":
                document.processed_date = datetime.utcnow()
            if chunk_count is not None:
                document.chunk_count = chunk_count
            db.commit()
    
    @staticmethod
    def delete_document(db: Session, document_id: str) -> bool:
        """Delete document and its chunks"""
        from .models import Document
        
        document = db.query(Document).filter(Document.id == document_id).first()
        if document:
            db.delete(document)
            db.commit()
            return True
        return False
    
    @staticmethod
    def create_document_chunks(db: Session, document_id: str, chunks_data: list):
        """Create document chunks"""
        from .models import DocumentChunk
        
        chunk_objects = []
        for chunk_data in chunks_data:
            chunk = DocumentChunk(
                document_id=document_id,
                chunk_index=chunk_data['chunk_index'],
                text_content=chunk_data['text'],
                chunk_length=chunk_data['length'],
                embedding_id=chunk_data['id']
            )
            chunk_objects.append(chunk)
        
        db.add_all(chunk_objects)
        db.commit()
        
        return len(chunk_objects)

    @staticmethod
    def get_all_chunks(db: Session):
        """Get all document chunks from database"""
        from .models import DocumentChunk

        chunks = db.query(DocumentChunk).all()
        return chunks