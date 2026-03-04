from typing import List, Optional, Dict
from app.services.llm_service import llm_service
from app.services.vector_store import vector_store_service
from app.core.logging import log
from app.core.config import settings
import time


class RAGEngine:
    
    async def retrieve_relevant_context(
        self,
        question: str,
        user_id: int,
        document_ids: Optional[List[int]] = None
    ) -> tuple[str, List[Dict]]:
        try:
            query_embedding = await llm_service.create_embedding(question)
            
            search_results = await vector_store_service.search_similar(
                query_vector=query_embedding,
                user_id=user_id,
                document_ids=document_ids,
                top_k=settings.TOP_K_RESULTS,
                score_threshold=settings.SIMILARITY_THRESHOLD
            )
            
            if not search_results:
                return "", []
            
            context_parts = []
            sources = []
            
            for result in search_results:
                payload = result["payload"]
                context_parts.append(payload.get("content", ""))
                
                sources.append({
                    "document_id": payload.get("document_id"),
                    "filename": payload.get("filename", "Unknown"),
                    "chunk_content": payload.get("content", "")[:200] + "...",
                    "similarity_score": result["score"]
                })
            
            context = "\n\n".join(context_parts)
            
            if len(context) > settings.MAX_CONTEXT_LENGTH:
                context = context[:settings.MAX_CONTEXT_LENGTH]
            
            return context, sources
        except Exception as e:
            log.error(f"Error retrieving context: {e}")
            raise
    
    async def generate_answer(
        self,
        question: str,
        user_id: int,
        document_ids: Optional[List[int]] = None,
        chat_history: Optional[List[Dict[str, str]]] = None
    ) -> tuple[str, List[Dict], float]:
        try:
            start_time = time.time()
            
            context, sources = await self.retrieve_relevant_context(
                question=question,
                user_id=user_id,
                document_ids=document_ids
            )
            
            if not context:
                answer = "I couldn't find any relevant information in your documents to answer this question. Please make sure you have uploaded documents related to your query."
                processing_time = time.time() - start_time
                return answer, [], processing_time
            
            answer = await llm_service.generate_answer(
                question=question,
                context=context,
                chat_history=chat_history
            )
            
            processing_time = time.time() - start_time
            
            log.info(f"Generated answer in {processing_time:.2f}s with {len(sources)} sources")
            
            return answer, sources, processing_time
        except Exception as e:
            log.error(f"Error generating answer: {e}")
            raise


rag_engine = RAGEngine()
