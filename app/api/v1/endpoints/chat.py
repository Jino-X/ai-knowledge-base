from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.db.session import get_db
from app.schemas.chat import (
    QueryRequest,
    QueryResponse,
    ConversationWithMessages,
    ConversationList,
    SourceDocument
)
from app.models.chat import Conversation, Message
from app.models.user import User
from app.models.document import Document as DocumentModel
from app.api.deps import get_current_user
from app.services.rag_engine import rag_engine
from app.services.llm_service import llm_service
from app.core.logging import log
from typing import List
import json

router = APIRouter()


@router.post("/query", response_model=QueryResponse)
async def query_documents(
    query: QueryRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    if query.document_ids:
        result = await db.execute(
            select(DocumentModel).filter(
                DocumentModel.id.in_(query.document_ids),
                DocumentModel.user_id == current_user.id
            )
        )
        documents = result.scalars().all()
        
        if len(documents) != len(query.document_ids):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="One or more documents not found"
            )
    
    conversation = None
    chat_history = None
    
    if query.conversation_id:
        result = await db.execute(
            select(Conversation).filter(
                Conversation.id == query.conversation_id,
                Conversation.user_id == current_user.id
            )
        )
        conversation = result.scalar_one_or_none()
        
        if not conversation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found"
            )
        
        result = await db.execute(
            select(Message)
            .filter(Message.conversation_id == conversation.id)
            .order_by(Message.created_at.asc())
        )
        messages = result.scalars().all()
        
        chat_history = [
            {"role": msg.role, "content": msg.content}
            for msg in messages[-10:]
        ]
    else:
        conversation = Conversation(
            user_id=current_user.id,
            title=None
        )
        db.add(conversation)
        await db.commit()
        await db.refresh(conversation)
    
    answer, sources, processing_time = await rag_engine.generate_answer(
        question=query.question,
        user_id=current_user.id,
        document_ids=query.document_ids,
        chat_history=chat_history
    )
    
    user_message = Message(
        conversation_id=conversation.id,
        role="user",
        content=query.question
    )
    db.add(user_message)
    
    assistant_message = Message(
        conversation_id=conversation.id,
        role="assistant",
        content=answer,
        sources=json.dumps([s for s in sources], default=str) if sources else None
    )
    db.add(assistant_message)
    
    if not conversation.title:
        title = await llm_service.generate_conversation_title(query.question)
        conversation.title = title
    
    await db.commit()
    await db.refresh(assistant_message)
    
    log.info(f"Query processed for user {current_user.id} in conversation {conversation.id}")
    
    source_documents = [
        SourceDocument(**source) for source in sources
    ] if sources else []
    
    return QueryResponse(
        answer=answer,
        conversation_id=conversation.id,
        message_id=assistant_message.id,
        sources=source_documents,
        processing_time=processing_time
    )


@router.get("/conversations", response_model=ConversationList)
async def list_conversations(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Conversation)
        .filter(Conversation.user_id == current_user.id)
        .order_by(Conversation.updated_at.desc())
    )
    conversations = result.scalars().all()
    
    count_result = await db.execute(
        select(func.count(Conversation.id))
        .filter(Conversation.user_id == current_user.id)
    )
    total = count_result.scalar()
    
    return ConversationList(
        conversations=conversations,
        total=total
    )


@router.get("/conversations/{conversation_id}", response_model=ConversationWithMessages)
async def get_conversation(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Conversation).filter(
            Conversation.id == conversation_id,
            Conversation.user_id == current_user.id
        )
    )
    conversation = result.scalar_one_or_none()
    
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )
    
    result = await db.execute(
        select(Message)
        .filter(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.asc())
    )
    messages = result.scalars().all()
    
    return ConversationWithMessages(
        id=conversation.id,
        user_id=conversation.user_id,
        title=conversation.title,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
        messages=messages
    )


@router.delete("/conversations/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_conversation(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Conversation).filter(
            Conversation.id == conversation_id,
            Conversation.user_id == current_user.id
        )
    )
    conversation = result.scalar_one_or_none()
    
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )
    
    await db.delete(conversation)
    await db.commit()
    
    log.info(f"Conversation deleted: {conversation_id} by user {current_user.id}")
    
    return None
