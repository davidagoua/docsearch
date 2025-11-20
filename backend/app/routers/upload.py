from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Document
from app.schemas import DocumentResponse
from app.rabbitmq import rabbitmq_producer
from app.config import settings
import os
import uuid
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["upload"])


@router.post("/upload", response_model=DocumentResponse)
async def upload_pdf(
    file: UploadFile = File(...),
    name: str = Form(...),
    author: str = Form(...),
    db: Session = Depends(get_db)
):
    """
    Upload a PDF file with metadata
    - Saves file to storage
    - Stores metadata in PostgreSQL
    - Publishes processing job to RabbitMQ
    """
    # Validate file type
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    
    # Generate unique filename
    file_extension = os.path.splitext(file.filename)[1]
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = os.path.join(settings.upload_dir, unique_filename)
    
    # Ensure upload directory exists
    os.makedirs(settings.upload_dir, exist_ok=True)
    
    try:
        # Save file to disk
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Create database record
        document = Document(
            name=name,
            author=author,
            file_path=file_path,
            indexed=False
        )
        db.add(document)
        db.commit()
        db.refresh(document)
        
        # Publish job to RabbitMQ
        try:
            rabbitmq_producer.publish_job(document.id, file_path)
        except Exception as e:
            logger.error(f"Failed to publish job: {e}")
            # Don't fail the upload if RabbitMQ is down
        
        logger.info(f"Uploaded document {document.id}: {name}")
        return document
        
    except Exception as e:
        # Cleanup file if database operation fails
        if os.path.exists(file_path):
            os.remove(file_path)
        logger.error(f"Upload failed: {e}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")
