"""
Mock storage service for local development without MinIO
"""
import os
import shutil
from typing import BinaryIO
from app.core.logging import log


class MockStorageService:
    def __init__(self):
        self.storage_dir = "local_storage"
        os.makedirs(self.storage_dir, exist_ok=True)
    
    async def upload_file(self, file_path: str, file_data: BinaryIO, content_type: str) -> str:
        try:
            full_path = os.path.join(self.storage_dir, file_path)
            
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            
            # Save file
            with open(full_path, 'wb') as f:
                file_data.seek(0)
                shutil.copyfileobj(file_data, f)
            
            log.info(f"Uploaded file: {file_path}")
            return file_path
        except Exception as e:
            log.error(f"Error uploading file {file_path}: {e}")
            raise
    
    async def download_file(self, file_path: str) -> bytes:
        try:
            full_path = os.path.join(self.storage_dir, file_path)
            with open(full_path, 'rb') as f:
                return f.read()
        except Exception as e:
            log.error(f"Error downloading file {file_path}: {e}")
            raise
    
    async def delete_file(self, file_path: str) -> bool:
        try:
            full_path = os.path.join(self.storage_dir, file_path)
            if os.path.exists(full_path):
                os.remove(full_path)
                log.info(f"Deleted file: {file_path}")
                return True
            return False
        except Exception as e:
            log.error(f"Error deleting file {file_path}: {e}")
            return False
    
    async def file_exists(self, file_path: str) -> bool:
        full_path = os.path.join(self.storage_dir, file_path)
        return os.path.exists(full_path)


# Create instance
mock_storage_service = MockStorageService()
