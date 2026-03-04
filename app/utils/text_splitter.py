from typing import List
from app.core.config import settings


class TextSplitter:
    def __init__(self, chunk_size: int = None, chunk_overlap: int = None):
        self.chunk_size = chunk_size or settings.CHUNK_SIZE
        self.chunk_overlap = chunk_overlap or settings.CHUNK_OVERLAP
    
    def split_text(self, text: str) -> List[str]:
        if not text:
            return []
        
        chunks = []
        start = 0
        text_length = len(text)
        
        while start < text_length:
            end = start + self.chunk_size
            
            if end < text_length:
                last_period = text.rfind('.', start, end)
                last_newline = text.rfind('\n', start, end)
                last_space = text.rfind(' ', start, end)
                
                split_point = max(last_period, last_newline, last_space)
                
                if split_point > start:
                    end = split_point + 1
            
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            start = end - self.chunk_overlap if end < text_length else end
        
        return chunks
    
    def split_text_with_metadata(self, text: str, metadata: dict = None) -> List[dict]:
        chunks = self.split_text(text)
        result = []
        
        for i, chunk in enumerate(chunks):
            chunk_data = {
                "content": chunk,
                "chunk_index": i,
                "total_chunks": len(chunks)
            }
            
            if metadata:
                chunk_data.update(metadata)
            
            result.append(chunk_data)
        
        return result


text_splitter = TextSplitter()
