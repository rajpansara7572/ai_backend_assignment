from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.api.dependencies import get_db
from app.models.models import DocumentNode
from app.schemas.schemas import DocumentNodeResponse, DocumentNodeDetailResponse

router = APIRouter()

@router.get("/documents", response_model=List[DocumentNodeResponse])
def get_top_level_documents(db: Session = Depends(get_db)):
    """
    Returns all top-level headings (nodes without a parent).
    Uses SQLAlchemy to query where parent_id is None.
    """
    top_level_nodes = db.query(DocumentNode).filter(DocumentNode.parent_id == None).all()
    return top_level_nodes


@router.get("/documents/search/", response_model=List[DocumentNodeResponse])
def search_documents(query: str, db: Session = Depends(get_db)):
    """
    Search for documents by partial keywords.
    Because heading and body are both stored in the `content` field,
    querying it naturally searches both.
    """
    search_pattern = f"%{query}%"
    # SQLAlchemy's ilike() provides case-insensitive LIKE operations
    results = db.query(DocumentNode).filter(DocumentNode.content.ilike(search_pattern)).all()
    return results


@router.get("/documents/{document_id}", response_model=DocumentNodeDetailResponse)
def get_document(document_id: int, db: Session = Depends(get_db)):
    """
    Returns a specific document node by ID.
    Includes heading, body, and all children recursively.
    """
    # Validation / Fetching
    node = db.query(DocumentNode).filter(DocumentNode.id == document_id).first()
    
    # Error Handling
    if not node:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"DocumentNode with ID {document_id} not found."
        )
        
    return node
