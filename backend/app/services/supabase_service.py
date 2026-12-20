"""Supabase integration service for file storage and authentication."""

from typing import Optional, BinaryIO
import logging

logger = logging.getLogger(__name__)


def _get_client():
    """Get Supabase client with lazy import."""
    from supabase import create_client
    from app.core.config import settings
    
    return create_client(
        supabase_url=settings.SUPABASE_URL,
        supabase_key=settings.SUPABASE_KEY
    )


class SupabaseService:
    """Service for interacting with Supabase storage and database."""
    
    _client = None
    
    @classmethod
    def get_client(cls):
        """Get or create Supabase client."""
        if cls._client is None:
            cls._client = _get_client()
        return cls._client
    
    @classmethod
    def upload_file(
        cls,
        bucket: str,
        file_path: str,
        file_data: BinaryIO,
        content_type: Optional[str] = None
    ) -> dict:
        """Upload a file to Supabase storage."""
        try:
            client = cls.get_client()
            response = client.storage.from_(bucket).upload(
                file_path,
                file_data,
                {"contentType": content_type or "application/octet-stream"}
            )
            logger.info(f"File uploaded successfully: {file_path}")
            return {"success": True, "path": response.path if hasattr(response, 'path') else file_path}
        except Exception as e:
            logger.error(f"Error uploading file: {str(e)}")
            return {"success": False, "error": str(e)}
    
    @classmethod
    def download_file(cls, bucket: str, file_path: str) -> Optional[bytes]:
        """Download a file from Supabase storage."""
        try:
            client = cls.get_client()
            response = client.storage.from_(bucket).download(file_path)
            logger.info(f"File downloaded successfully: {file_path}")
            return response
        except Exception as e:
            logger.error(f"Error downloading file: {str(e)}")
            return None
    
    @classmethod
    def delete_file(cls, bucket: str, file_path: str) -> bool:
        """Delete a file from Supabase storage."""
        try:
            client = cls.get_client()
            client.storage.from_(bucket).remove([file_path])
            logger.info(f"File deleted successfully: {file_path}")
            return True
        except Exception as e:
            logger.error(f"Error deleting file: {str(e)}")
            return False
    
    @classmethod
    def list_files(cls, bucket: str, path: str = "") -> Optional[list]:
        """List files in a Supabase storage bucket."""
        try:
            client = cls.get_client()
            response = client.storage.from_(bucket).list(path)
            logger.info(f"Listed files in {bucket}/{path}")
            return response
        except Exception as e:
            logger.error(f"Error listing files: {str(e)}")
            return None
    
    @classmethod
    def get_public_url(cls, bucket: str, file_path: str) -> str:
        """Get the public URL for a file in Supabase storage."""
        try:
            client = cls.get_client()
            url = client.storage.from_(bucket).get_public_url(file_path)
            return url
        except Exception as e:
            logger.error(f"Error getting public URL: {str(e)}")
            return ""
