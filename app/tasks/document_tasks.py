from app.tasks.celery_app import celery_app
from app.services.storage import storage_service
from app.services.document_processor import document_processor
from app.services.llm_service import llm_service
from app.services.vector_store import vector_store_service
from app.db.session import AsyncSessionLocal
from app.models.document import Document, DocumentChunk, DocumentStatus
from sqlalchemy import select
from app.core.logging import log
from datetime import datetime
import json


@celery_app.task(bind=True, max_retries=3)
def process_document_task(self, document_id: int):
    import asyncio
    return asyncio.run(process_document_async(self, document_id))


async def process_document_async(task, document_id: int):
    async with AsyncSessionLocal() as db:
        try:
            result = await db.execute(select(Document).filter(Document.id == document_id))
            document = result.scalar_one_or_none()
            
            if not document:
                log.error(f"Document {document_id} not found")
                return {"status": "error", "message": "Document not found"}
            
            document.status = DocumentStatus.PROCESSING
            await db.commit()
            
            file_data = await storage_service.download_file(document.file_path)
            
            chunks = await document_processor.process_and_chunk_document(
                file_data=file_data,
                file_type=document.file_type,
                metadata={
                    "document_id": document.id,
                    "filename": document.original_filename,
                    "user_id": document.user_id
                }
            )
            
            if not chunks:
                raise ValueError("No chunks generated from document")
            
            chunk_texts = [chunk["content"] for chunk in chunks]
            embeddings = await llm_service.create_embeddings_batch(chunk_texts)
            
            vector_ids = await vector_store_service.add_vectors(
                vectors=embeddings,
                payloads=chunks,
                user_id=document.user_id,
                document_id=document.id
            )
            
            for i, (chunk, vector_id) in enumerate(zip(chunks, vector_ids)):
                db_chunk = DocumentChunk(
                    document_id=document.id,
                    chunk_index=i,
                    content=chunk["content"],
                    vector_id=vector_id,
                    chunk_metadata=json.dumps(chunk)
                )
                db.add(db_chunk)
            
            document.status = DocumentStatus.COMPLETED
            document.chunk_count = len(chunks)
            document.processed_at = datetime.utcnow()
            document.error_message = None
            
            await db.commit()
            
            log.info(f"Successfully processed document {document_id} with {len(chunks)} chunks")
            return {
                "status": "success",
                "document_id": document_id,
                "chunks_created": len(chunks)
            }
            
        except Exception as e:
            log.error(f"Error processing document {document_id}: {e}")
            
            if document:
                document.status = DocumentStatus.FAILED
                document.error_message = str(e)
                await db.commit()
            
            raise self.retry(exc=e, countdown=60)
