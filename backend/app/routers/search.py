from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Document
from app.schemas import SearchResponse, SearchResult
from app.meilisearch_client import meilisearch_client
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["search"])


@router.get("/search", response_model=SearchResponse)
async def search_documents(
    q: str = Query(..., description="Search query"),
    limit: int = Query(20, ge=1, le=100, description="Maximum number of results"),
    db: Session = Depends(get_db)
):
    """
    Search for documents by content
    - Queries Meilisearch for matching content
    - Enriches results with metadata from PostgreSQL
    """
    # Search in Meilisearch
    search_results = meilisearch_client.search(q, limit=limit)
    
    results = []
    for hit in search_results.get('hits', []):
        # Get document metadata from database
        document_id = hit.get('document_id')
        document = db.query(Document).filter(Document.id == document_id).first()
        
        if document:
            # Extract content snippet from highlighted results
            content_snippet = None
            if '_formatted' in hit and 'content' in hit['_formatted']:
                content = hit['_formatted']['content']
                # Take first 200 characters
                content_snippet = content[:200] + "..." if len(content) > 200 else content
            
            results.append(SearchResult(
                id=document.id,
                name=document.name,
                author=document.author,
                upload_date=document.upload_date,
                content_snippet=content_snippet,
                score=hit.get('_rankingScore')
            ))
    
    return SearchResponse(
        query=q,
        results=results,
        total=len(results),
        processing_time_ms=search_results.get('processingTimeMs', 0)
    )
