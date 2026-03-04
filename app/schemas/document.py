from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from app.models.document import DocumentStatus


class DocumentBase(BaseModel):
    filename: str
    original_filename: str


class DocumentCreate(DocumentBase):
    file_path: str
    file_size: int
    file_type: str


class DocumentUpdate(BaseModel):
    status: Optional[DocumentStatus] = None
    error_message: Optional[str] = None
    chunk_count: Optional[int] = None
    processed_at: Optional[datetime] = None


class DocumentInDB(DocumentBase):
    id: int
    user_id: int
    file_path: str
    file_size: int
    file_type: str
    status: DocumentStatus
    error_message: Optional[str] = None
    chunk_count: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    processed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class Document(DocumentInDB):
    pass


class DocumentList(BaseModel):
    documents: List[Document]
    total: int
    page: int
    page_size: int


class DocumentUploadResponse(BaseModel):
    document_id: int
    filename: str
    status: str
    message: str
