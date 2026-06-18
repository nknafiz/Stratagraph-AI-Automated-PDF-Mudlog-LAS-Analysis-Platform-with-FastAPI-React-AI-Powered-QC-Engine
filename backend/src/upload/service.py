import os
import magic
from typing import Optional, Tuple
from supabase import create_client, Client
from src.core.config import settings
from src.core.exceptions import FileUploadError


class SupabaseStorageService:
    """Service for handling file uploads to Supabase storage with local fallback."""

    def __init__(self):
        self.client: Optional[Client] = None
        self.use_local_storage = False
        self.local_upload_dir = os.path.join(os.getcwd(), "uploads")
        self._initialize_client()

    def _initialize_client(self):
        """Initialize Supabase client, fallback to local storage if not configured."""
        if settings.SUPABASE_URL and settings.SUPABASE_KEY:
            try:
                self.client = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)
                print("✓ Supabase initialized")
            except Exception as e:
                print(f"⚠ Supabase initialization failed: {e}. Using local storage.")
                self.use_local_storage = True
        else:
            # Use local storage as fallback for development
            self.use_local_storage = True
            print("⚠ Supabase not configured. Using local storage.")
        
        # Create local upload directory if using local storage
        if self.use_local_storage:
            os.makedirs(self.local_upload_dir, exist_ok=True)

    def validate_file_type(self, file_content: bytes, declared_type: str) -> bool:
        """
        Validate file type using magic bytes (server-side validation).
        """
        mime = magic.Magic(mime=True)
        detected_mime = mime.from_buffer(file_content)

        # Map file types to expected MIME types
        type_mime_map = {
            "daily_report": ["application/pdf"],
            "mudlog_1in": ["application/pdf"],
            "mudlog_5in": ["application/pdf"],
            "las": ["text/plain", "application/octet-stream"],
            "general_pdf": ["application/pdf"]
        }

        expected_mimes = type_mime_map.get(declared_type, ["application/pdf"])

        if not expected_mimes:
            return False

        return detected_mime in expected_mimes

    async def upload_file(
        self,
        file_content: bytes,
        filename: str,
        file_type: str
    ) -> Tuple[str, int]:
        """
        Upload file to Supabase storage or local storage.

        Returns:
            Tuple of (storage_path, file_size)
        """
        # Validate file type
        if not self.validate_file_type(file_content, file_type):
            raise FileUploadError(f"Invalid file type for {file_type}")

        # Check file size
        file_size = len(file_content)
        if file_size > settings.MAX_UPLOAD_SIZE:
            raise FileUploadError(f"File size exceeds maximum allowed size of {settings.MAX_UPLOAD_SIZE} bytes")

        # Generate unique storage path
        storage_path = f"{settings.SUPABASE_BUCKET}/{file_type}/{filename}"

        try:
            if self.use_local_storage:
                # Save to local storage
                local_dir = os.path.join(self.local_upload_dir, file_type)
                os.makedirs(local_dir, exist_ok=True)
                
                local_file_path = os.path.join(local_dir, filename)
                with open(local_file_path, 'wb') as f:
                    f.write(file_content)
                
                print(f"✓ File saved to local storage: {local_file_path}")
                return storage_path, file_size
            else:
                # Upload to Supabase
                self.client.storage.from_(settings.SUPABASE_BUCKET).upload(
                    path=storage_path,
                    file=file_content,
                    file_options={"content-type": "application/octet-stream"}
                )
                print(f"✓ File uploaded to Supabase: {storage_path}")
                return storage_path, file_size

        except Exception as e:
            raise FileUploadError(f"Failed to upload file: {str(e)}")

    def get_signed_url(self, storage_path: str, expires_in: int = 3600) -> str:
        """
        Generate a signed URL for file access.

        Args:
            storage_path: Path to file in Supabase storage
            expires_in: URL expiry time in seconds (default 1 hour)

        Returns:
            Signed URL string or local file path
        """
        try:
            if self.use_local_storage:
                # For local storage, return the file path or a simple URL reference
                return f"/uploads/{storage_path}"
            else:
                # Generate signed URL from Supabase
                filename = storage_path.split("/")[-1]
                signed_url = self.client.storage.from_(settings.SUPABASE_BUCKET).create_signed_url(
                    path=filename,
                    expires_in=expires_in
                )
                return signed_url

        except Exception as e:
            raise FileUploadError(f"Failed to generate signed URL: {str(e)}")

    def delete_file(self, storage_path: str) -> bool:
        """
        Delete file from storage.
        """
        try:
            if self.use_local_storage:
                # Delete from local storage
                local_dir = os.path.join(self.local_upload_dir, storage_path)
                if os.path.exists(local_dir):
                    os.remove(local_dir)
                    print(f"✓ File deleted from local storage: {local_dir}")
                return True
            else:
                # Delete from Supabase
                filename = storage_path.split("/")[-1]
                self.client.storage.from_(settings.SUPABASE_BUCKET).remove([filename])
                print(f"✓ File deleted from Supabase: {storage_path}")
                return True
        except Exception as e:
            raise FileUploadError(f"Failed to delete file: {str(e)}")


# Global storage service instance
storage_service = SupabaseStorageService()
