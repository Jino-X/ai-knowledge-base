from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, delete
from app.db.session import get_db
from app.schemas.document import Document, DocumentList, DocumentUploadResponse
from app.models.document import Document as DocumentModel, DocumentChunk, DocumentStatus
from app.models.user import User
from app.api.deps import get_current_user
from app.services.storage import storage_service
from app.services.vector_store import vector_store_service
from app.tasks.document_tasks import process_document_task
from app.core.config import settings
from app.core.logging import log
from typing import List
import uuid
import io

router = APIRouter()


@router.post("/upload", response_model=DocumentUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    if file.size > settings.max_file_size_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File size exceeds maximum allowed size of {settings.MAX_FILE_SIZE_MB}MB"
        )
    
    file_extension = file.filename.split(".")[-1].lower()
    if file_extension not in settings.allowed_extensions_list:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type not supported. Allowed types: {settings.ALLOWED_EXTENSIONS}"
        )
    
    unique_filename = f"{current_user.id}/{uuid.uuid4()}_{file.filename}"
    
    file_content = await file.read()
    file_data = io.BytesIO(file_content)
    
    await storage_service.upload_file(
        file_path=unique_filename,
        file_data=file_data,
        content_type=file.content_type or "application/octet-stream"
    )
    
    document = DocumentModel(
        user_id=current_user.id,
        filename=unique_filename,
        original_filename=file.filename,
        file_path=unique_filename,
        file_size=file.size,
        file_type=file_extension,
        status=DocumentStatus.UPLOADING
    )
    
    db.add(document)
    await db.commit()
    await db.refresh(document)
    
    process_document_task.delay(document.id)
    
    log.info(f"Document uploaded: {file.filename} by user {current_user.id}")
    
    return DocumentUploadResponse(
        document_id=document.id,
        filename=file.filename,
        status="processing",
        message="Document uploaded successfully and is being processed"
    )


@router.get("", response_model=DocumentList)
async def list_documents(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    offset = (page - 1) * page_size
    
    result = await db.execute(
        select(DocumentModel)
        .filter(DocumentModel.user_id == current_user.id)
        .order_by(DocumentModel.created_at.desc())
        .offset(offset)
        .limit(page_size)
    )
    documents = result.scalars().all()
    
    count_result = await db.execute(
        select(func.count(DocumentModel.id))
        .filter(DocumentModel.user_id == current_user.id)
    )
    total = count_result.scalar()
    
    return DocumentList(
        documents=documents,
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/{document_id}", response_model=Document)
async def get_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(DocumentModel).filter(
            DocumentModel.id == document_id,
            DocumentModel.user_id == current_user.id
        )
    )
    document = result.scalar_one_or_none()
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    return document


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(DocumentModel).filter(
            DocumentModel.id == document_id,
            DocumentModel.user_id == current_user.id
        )
    )
    document = result.scalar_one_or_none()
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    await storage_service.delete_file(document.file_path)
    
    await vector_store_service.delete_vectors_by_document(document_id)
    
    await db.delete(document)
    await db.commit()
    
    log.info(f"Document deleted: {document_id} by user {current_user.id}")
    
    return None
