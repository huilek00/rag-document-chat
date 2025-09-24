# src/api/routes/documents.py
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, BackgroundTasks
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import List, Optional
import os
import shutil
import uuid
from pathlib import Path
import time

from api.database.connection import get_database_session, DatabaseManager
from api.models.requests import DocumentReprocessRequest
from api.models.responses import DocumentUploadResponse, DocumentListResponse, DocumentInfo, DocumentStatus
from config import settings
from core.rag_system import RAGSystem

router = APIRouter()

def allowed_file(filename: str) -> bool:
    """Check if file extension is allowed"""
    return any(filename.lower().endswith(ext) for ext in settings.ALLOWED_FILE_TYPES)

def process_document_background(document_id: str, file_path: str, rag_system: RAGSystem):
    """Background task to process uploaded document"""
    db = next(get_database_session())
    
    try:
        # Update status to processing
        DatabaseManager.update_document_status(db, document_id, "processing")
        
        # Process the document using existing RAG system components
        from src.core.document_processor import read_pdf
        from src.core.text_chunker import clean_text, chunk_text

        
        # Read document
        if file_path.endswith('.pdf'):
            text = read_pdf(file_path)
        else:
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()
        
        # Clean and chunk text
        cleaned_text = clean_text(text)
        chunks = chunk_text(cleaned_text, settings.CHUNK_SIZE, settings.CHUNK_OVERLAP)
        
        # Create chunk data
        chunks_data = []
        for i, chunk in enumerate(chunks):
            chunk_data = {
                'id': f"{document_id}_{i:03d}",
                'document': Path(file_path).name,
                'chunk_index': i,
                'text': chunk,
                'length': len(chunk)
            }
            chunks_data.append(chunk_data)
        
        # Add to vector database
        rag_system.embeddings_manager.add_chunks_to_database(chunks_data)
        
        # Save chunks to SQL database
        DatabaseManager.create_document_chunks(db, document_id, chunks_data)
        
        # Update status to completed
        DatabaseManager.update_document_status(db, document_id, "completed", len(chunks_data))
        
    except Exception as e:
        print(f"Error processing document {document_id}: {e}")
        DatabaseManager.update_document_status(db, document_id, "failed")
    finally:
        db.close()

@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    rag_system: RAGSystem = Depends(),
    db: Session = Depends(get_database_session)
):
    """Upload a new document for processing"""
    
    # Validate file
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")
    
    if not allowed_file(file.filename):
        raise HTTPException(
            status_code=400, 
            detail=f"File type not allowed. Allowed types: {settings.ALLOWED_FILE_TYPES}"
        )
    
    if file.size and file.size > settings.MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400, 
            detail=f"File too large. Maximum size: {settings.MAX_FILE_SIZE / (1024*1024):.1f}MB"
        )
    
    try:
        # Generate unique filename
        file_extension = Path(file.filename).suffix
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_path = os.path.join(settings.UPLOAD_DIR, unique_filename)
        
        # Save uploaded file
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        file_size = len(content)
        
        # Create database record
        document_id = DatabaseManager.create_document(
            db, unique_filename, file.filename, file_size
        )
        
        # Start background processing
        background_tasks.add_task(
            process_document_background, 
            document_id, 
            file_path, 
            rag_system
        )
        
        return DocumentUploadResponse(
            document_id=document_id,
            filename=unique_filename,
            original_name=file.filename,
            file_size=file_size,
            status=DocumentStatus.PENDING,
            message="Document uploaded successfully and queued for processing"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to upload file: {str(e)}")

@router.get("", response_model=DocumentListResponse)
async def list_documents(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    db: Session = Depends(get_database_session)
):
    """List all uploaded documents"""
    
    try:
        documents = DatabaseManager.get_all_documents(db, skip, limit)
        
        # Filter by status if provided
        if status:
            documents = [doc for doc in documents if doc.status == status]
        
        document_infos = [
            DocumentInfo(
                id=doc.id,
                filename=doc.filename,
                original_name=doc.original_name,
                file_size=doc.file_size,
                upload_date=doc.upload_date,
                processed_date=doc.processed_date,
                status=DocumentStatus(doc.status),
                chunk_count=doc.chunk_count
            )
            for doc in documents
        ]
        
        return DocumentListResponse(
            documents=document_infos,
            total=len(document_infos)
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list documents: {str(e)}")

@router.get("/{document_id}", response_model=DocumentInfo)
async def get_document(
    document_id: str,
    db: Session = Depends(get_database_session)
):
    """Get specific document details"""
    
    document = DatabaseManager.get_document(db, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return DocumentInfo(
        id=document.id,
        filename=document.filename,
        original_name=document.original_name,
        file_size=document.file_size,
        upload_date=document.upload_date,
        processed_date=document.processed_date,
        status=DocumentStatus(document.status),
        chunk_count=document.chunk_count
    )

@router.delete("/{document_id}")
async def delete_document(
    document_id: str,
    db: Session = Depends(get_database_session)
):
    """Delete a document and its associated data"""
    
    # Get document info first
    document = DatabaseManager.get_document(db, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    try:
        # Delete physical file
        file_path = os.path.join(settings.UPLOAD_DIR, document.filename)
        if os.path.exists(file_path):
            os.remove(file_path)
        
        # Delete from database (cascades to chunks)
        success = DatabaseManager.delete_document(db, document_id)
        
        if success:
            return {"message": f"Document {document.original_name} deleted successfully"}
        else:
            raise HTTPException(status_code=500, detail="Failed to delete document from database")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete document: {str(e)}")

@router.post("/reprocess")
async def reprocess_documents(
    background_tasks: BackgroundTasks,
    request: DocumentReprocessRequest = DocumentReprocessRequest(),
    rag_system: RAGSystem = Depends(),
    db: Session = Depends(get_database_session)
):
    """Reprocess documents (rebuild embeddings)"""
    
    try:
        # Get documents to reprocess
        if request.document_ids:
            documents = [DatabaseManager.get_document(db, doc_id) for doc_id in request.document_ids]
            documents = [doc for doc in documents if doc is not None]
        else:
            documents = DatabaseManager.get_all_documents(db)
        
        if not documents:
            raise HTTPException(status_code=404, detail="No documents found to reprocess")
        
        # Reset vector database if reprocessing all
        if not request.document_ids:
            # TODO: Clear ChromaDB collection
            pass
        
        # Queue reprocessing tasks
        reprocessed_count = 0
        for document in documents:
            if document.status == "completed" and not request.force:
                continue
                
            file_path = os.path.join(settings.UPLOAD_DIR, document.filename)
            if os.path.exists(file_path):
                background_tasks.add_task(
                    process_document_background,
                    document.id,
                    file_path,
                    rag_system
                )
                reprocessed_count += 1
        
        return {
            "message": f"Queued {reprocessed_count} documents for reprocessing",
            "total_documents": len(documents),
            "reprocessed": reprocessed_count
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to reprocess documents: {str(e)}")
