from minio import Minio
from minio.error import S3Error
from app.core.config import settings
from app.core.logging import log
from typing import BinaryIO
import io


class StorageService:
    def __init__(self):
        self.client = Minio(
            settings.MINIO_ENDPOINT,
            access_key=settings.MINIO_ACCESS_KEY,
            secret_key=settings.MINIO_SECRET_KEY,
            secure=settings.MINIO_SECURE
        )
        self.bucket_name = settings.MINIO_BUCKET_NAME
        self._ensure_bucket_exists()
    
    def _ensure_bucket_exists(self):
        try:
            if not self.client.bucket_exists(self.bucket_name):
                self.client.make_bucket(self.bucket_name)
                log.info(f"Created bucket: {self.bucket_name}")
        except S3Error as e:
            log.error(f"Error ensuring bucket exists: {e}")
            raise
    
    async def upload_file(self, file_path: str, file_data: BinaryIO, content_type: str) -> str:
        try:
            file_size = file_data.seek(0, 2)
            file_data.seek(0)
            
            self.client.put_object(
                self.bucket_name,
                file_path,
                file_data,
                file_size,
                content_type=content_type
            )
            log.info(f"Uploaded file: {file_path}")
            return file_path
        except S3Error as e:
            log.error(f"Error uploading file {file_path}: {e}")
            raise
    
    async def download_file(self, file_path: str) -> bytes:
        try:
            response = self.client.get_object(self.bucket_name, file_path)
            data = response.read()
            response.close()
            response.release_conn()
            return data
        except S3Error as e:
            log.error(f"Error downloading file {file_path}: {e}")
            raise
    
    async def delete_file(self, file_path: str) -> bool:
        try:
            self.client.remove_object(self.bucket_name, file_path)
            log.info(f"Deleted file: {file_path}")
            return True
        except S3Error as e:
            log.error(f"Error deleting file {file_path}: {e}")
            return False
    
    async def file_exists(self, file_path: str) -> bool:
        try:
            self.client.stat_object(self.bucket_name, file_path)
            return True
        except S3Error:
            return False


storage_service = StorageService()
