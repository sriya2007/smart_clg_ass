"""
Document management routes
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
import logging
import os
import shutil

from app.core import get_db, settings
from app.services import DocumentService
from app.rag import get_rag_manager

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/documents", tags=["documents"])

# Ensure upload directory exists
UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "../../uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    doc_type: str = Form(...),
    category: str = Form(default="general"),
    db: Session = Depends(get_db)
):
    """
    Upload a campus document to be indexed in RAG
    
    Args:
        file: Document file
        doc_type: Type of document (academic, event, club, hostel, faq)
        category: Document category
        db: Database session
        
    Returns:
        Upload status
    """
    try:
        if doc_type not in ["academic", "event", "club", "hostel", "faq"]:
            raise HTTPException(
                status_code=400,
                detail="Invalid doc_type. Must be one of: academic, event, club, hostel, faq"
            )
        
        # Save file
        file_path = os.path.join(UPLOAD_DIR, file.filename)
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Read content to calculate hash
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        import hashlib
        content_hash = hashlib.sha256(content.encode()).hexdigest()
        
        # Check if document already exists
        existing = DocumentService.get_document_by_hash(db, content_hash)
        if existing:
            os.remove(file_path)
            return {
                "success": False,
                "message": "Document already exists",
                "document_id": existing.id
            }
        
        # Create database record
        doc_record = DocumentService.create_document(
            db=db,
            filename=file.filename,
            file_path=file_path,
            document_type=doc_type,
            category=category,
            content_hash=content_hash
        )
        
        # Add to RAG
        rag_manager = get_rag_manager()
        success, message, vector_id = rag_manager.add_documents(
            file_path=file_path,
            doc_type=doc_type,
            category=category
        )
        
        if success:
            doc_record.vector_store_id = vector_id
            db.add(doc_record)
            db.commit()
            
            return {
                "success": True,
                "message": "Document uploaded and indexed successfully",
                "document_id": doc_record.id,
                "filename": file.filename
            }
        else:
            # Rollback on RAG failure
            db.delete(doc_record)
            db.commit()
            os.remove(file_path)
            raise HTTPException(status_code=500, detail=message)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading document: {str(e)}")
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/list")
async def list_documents(
    doc_type: str = None,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """List uploaded documents"""
    try:
        if doc_type:
            documents = DocumentService.get_documents_by_type(db, doc_type, skip, limit)
        else:
            documents = db.query(DocumentService).offset(skip).limit(limit).all()
        
        return {
            "success": True,
            "total": len(documents),
            "documents": [
                {
                    "id": doc.id,
                    "filename": doc.filename,
                    "type": doc.document_type,
                    "category": doc.category,
                    "created_at": doc.created_at
                }
                for doc in documents
            ]
        }
    except Exception as e:
        logger.error(f"Error listing documents: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/documents/{document_id}")
async def delete_document(
    document_id: int,
    db: Session = Depends(get_db)
):
    """Delete a document"""
    try:
        document = db.query(DocumentService).filter(
            DocumentService.id == document_id
        ).first()
        
        if not document:
            raise HTTPException(status_code=404, detail="Document not found")
        
        # Mark as inactive rather than deleting
        document.is_active = False
        db.add(document)
        db.commit()
        
        return {
            "success": True,
            "message": "Document deleted"
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting document: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
