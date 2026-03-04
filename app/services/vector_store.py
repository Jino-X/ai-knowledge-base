from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue
from typing import List, Dict, Optional
from app.core.config import settings
from app.core.logging import log
import uuid


class VectorStoreService:
    def __init__(self):
        self.client = QdrantClient(
            url=settings.QDRANT_URL,
            api_key=settings.QDRANT_API_KEY if settings.QDRANT_API_KEY else None
        )
        self.collection_name = settings.QDRANT_COLLECTION_NAME
        self._ensure_collection_exists()
    
    def _ensure_collection_exists(self):
        try:
            collections = self.client.get_collections().collections
            collection_names = [col.name for col in collections]
            
            if self.collection_name not in collection_names:
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(
                        size=settings.VECTOR_DIMENSION,
                        distance=Distance.COSINE
                    )
                )
                log.info(f"Created collection: {self.collection_name}")
        except Exception as e:
            log.error(f"Error ensuring collection exists: {e}")
            raise
    
    async def add_vectors(
        self,
        vectors: List[List[float]],
        payloads: List[Dict],
        user_id: int,
        document_id: int
    ) -> List[str]:
        try:
            points = []
            vector_ids = []
            
            for vector, payload in zip(vectors, payloads):
                vector_id = str(uuid.uuid4())
                vector_ids.append(vector_id)
                
                payload.update({
                    "user_id": user_id,
                    "document_id": document_id
                })
                
                points.append(
                    PointStruct(
                        id=vector_id,
                        vector=vector,
                        payload=payload
                    )
                )
            
            self.client.upsert(
                collection_name=self.collection_name,
                points=points
            )
            
            log.info(f"Added {len(vector_ids)} vectors for document {document_id}")
            return vector_ids
        except Exception as e:
            log.error(f"Error adding vectors: {e}")
            raise
    
    async def search_similar(
        self,
        query_vector: List[float],
        user_id: int,
        document_ids: Optional[List[int]] = None,
        top_k: int = None,
        score_threshold: float = None
    ) -> List[Dict]:
        try:
            if top_k is None:
                top_k = settings.TOP_K_RESULTS
            if score_threshold is None:
                score_threshold = settings.SIMILARITY_THRESHOLD
            
            query_filter = Filter(
                must=[
                    FieldCondition(
                        key="user_id",
                        match=MatchValue(value=user_id)
                    )
                ]
            )
            
            if document_ids:
                query_filter.must.append(
                    FieldCondition(
                        key="document_id",
                        match=MatchValue(value=document_ids[0]) if len(document_ids) == 1 else None
                    )
                )
            
            results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_vector,
                query_filter=query_filter,
                limit=top_k,
                score_threshold=score_threshold
            )
            
            search_results = []
            for result in results:
                search_results.append({
                    "id": result.id,
                    "score": result.score,
                    "payload": result.payload
                })
            
            log.info(f"Found {len(search_results)} similar vectors for user {user_id}")
            return search_results
        except Exception as e:
            log.error(f"Error searching vectors: {e}")
            raise
    
    async def delete_vectors_by_document(self, document_id: int) -> bool:
        try:
            self.client.delete(
                collection_name=self.collection_name,
                points_selector=Filter(
                    must=[
                        FieldCondition(
                            key="document_id",
                            match=MatchValue(value=document_id)
                        )
                    ]
                )
            )
            log.info(f"Deleted vectors for document {document_id}")
            return True
        except Exception as e:
            log.error(f"Error deleting vectors for document {document_id}: {e}")
            return False
    
    async def delete_vectors_by_user(self, user_id: int) -> bool:
        try:
            self.client.delete(
                collection_name=self.collection_name,
                points_selector=Filter(
                    must=[
                        FieldCondition(
                            key="user_id",
                            match=MatchValue(value=user_id)
                        )
                    ]
                )
            )
            log.info(f"Deleted all vectors for user {user_id}")
            return True
        except Exception as e:
            log.error(f"Error deleting vectors for user {user_id}: {e}")
            return False


vector_store_service = VectorStoreService()
