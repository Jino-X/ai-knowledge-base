"""
Mock vector store for local development without Qdrant
"""
from typing import List, Dict, Optional
import json
import os
from app.core.logging import log
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity


class MockVectorStoreService:
    def __init__(self):
        self.storage_file = "local_vectors.json"
        self.vectors = self._load_vectors()
    
    def _load_vectors(self) -> Dict:
        if os.path.exists(self.storage_file):
            try:
                with open(self.storage_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                log.warning(f"Could not load vectors: {e}")
        return {"vectors": [], "payloads": []}
    
    def _save_vectors(self):
        try:
            with open(self.storage_file, 'w') as f:
                json.dump(self.vectors, f)
        except Exception as e:
            log.error(f"Could not save vectors: {e}")
    
    async def add_vectors(
        self,
        vectors: List[List[float]],
        payloads: List[Dict],
        user_id: int,
        document_id: int
    ) -> List[str]:
        try:
            vector_ids = []
            
            for vector, payload in zip(vectors, payloads):
                vector_id = f"vec_{len(self.vectors['vectors'])}"
                vector_ids.append(vector_id)
                
                payload.update({
                    "user_id": user_id,
                    "document_id": document_id,
                    "vector_id": vector_id
                })
                
                self.vectors["vectors"].append(vector)
                self.vectors["payloads"].append(payload)
            
            self._save_vectors()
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
        top_k: int = 5,
        score_threshold: float = 0.7
    ) -> List[Dict]:
        try:
            if not self.vectors["vectors"]:
                return []
            
            # Filter by user_id and document_ids
            filtered_indices = []
            for i, payload in enumerate(self.vectors["payloads"]):
                if payload.get("user_id") != user_id:
                    continue
                if document_ids and payload.get("document_id") not in document_ids:
                    continue
                filtered_indices.append(i)
            
            if not filtered_indices:
                return []
            
            # Calculate similarities
            query_vector = np.array(query_vector).reshape(1, -1)
            filtered_vectors = np.array([self.vectors["vectors"][i] for i in filtered_indices])
            
            similarities = cosine_similarity(query_vector, filtered_vectors)[0]
            
            # Get top results
            results = []
            for i, similarity in enumerate(similarities):
                if similarity >= score_threshold:
                    original_index = filtered_indices[i]
                    results.append({
                        "id": self.vectors["payloads"][original_index]["vector_id"],
                        "score": float(similarity),
                        "payload": self.vectors["payloads"][original_index]
                    })
            
            # Sort by similarity and return top_k
            results.sort(key=lambda x: x["score"], reverse=True)
            return results[:top_k]
            
        except Exception as e:
            log.error(f"Error searching vectors: {e}")
            return []
    
    async def delete_vectors_by_document(self, document_id: int) -> bool:
        try:
            # Remove vectors and payloads for the document
            new_vectors = []
            new_payloads = []
            
            for vector, payload in zip(self.vectors["vectors"], self.vectors["payloads"]):
                if payload.get("document_id") != document_id:
                    new_vectors.append(vector)
                    new_payloads.append(payload)
            
            self.vectors["vectors"] = new_vectors
            self.vectors["payloads"] = new_payloads
            self._save_vectors()
            
            log.info(f"Deleted vectors for document {document_id}")
            return True
        except Exception as e:
            log.error(f"Error deleting vectors for document {document_id}: {e}")
            return False
    
    async def delete_vectors_by_user(self, user_id: int) -> bool:
        try:
            # Remove vectors and payloads for the user
            new_vectors = []
            new_payloads = []
            
            for vector, payload in zip(self.vectors["vectors"], self.vectors["payloads"]):
                if payload.get("user_id") != user_id:
                    new_vectors.append(vector)
                    new_payloads.append(payload)
            
            self.vectors["vectors"] = new_vectors
            self.vectors["payloads"] = new_payloads
            self._save_vectors()
            
            log.info(f"Deleted all vectors for user {user_id}")
            return True
        except Exception as e:
            log.error(f"Error deleting vectors for user {user_id}: {e}")
            return False


# Create instance
mock_vector_store_service = MockVectorStoreService()
