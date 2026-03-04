from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class MessageBase(BaseModel):
    role: str
    content: str


class MessageCreate(MessageBase):
    conversation_id: int
    sources: Optional[str] = None


class Message(MessageBase):
    id: int
    conversation_id: int
    sources: Optional[str] = None
    is_regenerated: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class ConversationBase(BaseModel):
    title: Optional[str] = None


class ConversationCreate(ConversationBase):
    user_id: int


class Conversation(ConversationBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class ConversationWithMessages(Conversation):
    messages: List[Message] = []


class QueryRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)
    conversation_id: Optional[int] = None
    document_ids: Optional[List[int]] = None


class SourceDocument(BaseModel):
    document_id: int
    filename: str
    chunk_content: str
    similarity_score: float


class QueryResponse(BaseModel):
    answer: str
    conversation_id: int
    message_id: int
    sources: List[SourceDocument]
    processing_time: float


class ConversationList(BaseModel):
    conversations: List[Conversation]
    total: int
