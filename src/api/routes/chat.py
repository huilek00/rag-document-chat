# src/api/routes/chat.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import time
from typing import List

from api.database.connection import get_database_session
from api.models.requests import ChatQueryRequest, CustomSearchRequest
from api.models.responses import ChatResponse, SearchResult, SummaryResponse
from core.rag_system import RAGSystem

router = APIRouter()

def convert_search_results(results: List[dict]) -> List[SearchResult]:
    """Convert RAG search results to API response format"""
    return [
        SearchResult(
            id=result.get('id', ''),
            document=result.get('document', ''),
            text=result.get('text', ''),
            full_text=result.get('full_text'),
            distance=result.get('distance')
        )
        for result in results
    ]

@router.post("/query", response_model=ChatResponse)
async def chat_query(
    request: ChatQueryRequest,
    rag_system: RAGSystem = Depends()
):
    """Ask a question using RAG system"""
    
    start_time = time.time()
    
    try:
        # Get search results
        search_results = rag_system.embeddings_manager.search_similar_chunks(
            request.question, 
            top_k=request.max_results
        )
        
        if not search_results['results']:
            raise HTTPException(
                status_code=404, 
                detail="No relevant information found for your question"
            )
        
        # Generate answer
        answer = rag_system.llm_manager.generate_answer(
            request.question, 
            search_results['results']
        )
        
        # Convert results
        sources = convert_search_results(search_results['results'])
        
        processing_time = time.time() - start_time
        
        return ChatResponse(
            question=request.question,
            answer=answer,
            sources=sources,
            metadata={
                "search_query": request.question,
                "results_found": len(sources),
                "max_requested": request.max_results
            },
            processing_time=processing_time
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process query: {str(e)}")

@router.post("/search", response_model=ChatResponse)
async def custom_search(
    request: CustomSearchRequest,
    rag_system: RAGSystem = Depends()
):
    """Search with custom terms"""
    
    start_time = time.time()
    
    try:
        # Collect results from all search terms
        all_results = []
        for term in request.search_terms:
            search_results = rag_system.embeddings_manager.search_similar_chunks(
                term, 
                top_k=3  # Fewer results per term
            )
            all_results.extend(search_results['results'])
        
        # Remove duplicates and limit results
        unique_results = []
        seen_ids = set()
        for result in all_results:
            if result['id'] not in seen_ids:
                seen_ids.add(result['id'])
                unique_results.append(result)
                if len(unique_results) >= request.max_results:
                    break
        
        if not unique_results:
            raise HTTPException(
                status_code=404,
                detail=f"No relevant information found for search terms: {request.search_terms}"
            )
        
        # Generate answer
        answer = rag_system.llm_manager.generate_answer(
            request.question,
            unique_results
        )
        
        sources = convert_search_results(unique_results)
        processing_time = time.time() - start_time
        
        return ChatResponse(
            question=request.question,
            answer=answer,
            sources=sources,
            metadata={
                "search_terms": request.search_terms,
                "results_found": len(sources),
                "max_requested": request.max_results
            },
            processing_time=processing_time
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process custom search: {str(e)}")

@router.get("/summary", response_model=SummaryResponse)
async def get_summary(
    rag_system: RAGSystem = Depends(),
    db: Session = Depends(get_database_session)
):
    """Get summary of all documents"""
    
    start_time = time.time()
    
    try:
        # Get sample of documents for overview
        from api.database.models import Document
        documents = db.query(Document).filter(Document.status == "completed").all()
        
        if not documents:
            raise HTTPException(status_code=404, detail="No processed documents found")
        
        # Get document summaries using RAG system
        sample_results = rag_system.embeddings_manager.search_similar_chunks(
            "summary overview main points", 
            top_k=10
        )
        
        # Group results by document
        doc_groups = {}
        for result in sample_results['results']:
            doc_name = result['document']
            if doc_name not in doc_groups:
                doc_groups[doc_name] = []
            doc_groups[doc_name].append(result['full_text'] or result['text'])
        
        # Generate combined summary
        combined_text = ""
        for doc_name, texts in doc_groups.items():
            combined_text += f"\n\nDocument: {doc_name}\n"
            combined_text += "\n".join(texts[:3])  # Use top 3 chunks per doc
        
        summary = rag_system.llm_manager.generate_summary(combined_text, max_length=500)
        
        processing_time = time.time() - start_time
        
        return SummaryResponse(
            summary=summary,
            document_count=len(documents),
            documents=[doc.original_name for doc in documents],
            processing_time=processing_time
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate summary: {str(e)}")