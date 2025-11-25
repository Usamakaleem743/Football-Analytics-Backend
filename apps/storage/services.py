"""
Storage service for S3-compatible storage (R2/B2/MinIO)
"""
import boto3
from boto3.s3.transfer import TransferConfig
from botocore.client import Config
from botocore.exceptions import ClientError
from django.conf import settings
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class StorageService:
    """S3-compatible storage service"""
    
    def __init__(self):
        self.backend = settings.STORAGE_BACKEND
        self._client = None
        self._bucket_name = None
        self._initialized = False
    
    def _initialize_client(self):
        """Initialize S3 client based on backend"""
        
        # Skip initialization if no credentials are configured
        if self.backend == 'local':
            logger.info("Using local storage backend (not implemented)")
            return
        
        if self.backend == 'r2':
            # Skip if credentials not set
            if not settings.R2_ENDPOINT_URL or not settings.R2_ACCESS_KEY_ID:
                logger.warning("R2 credentials not configured, storage will not be available")
                return
                
            self._client = boto3.client(
                's3',
                endpoint_url=settings.R2_ENDPOINT_URL,
                aws_access_key_id=settings.R2_ACCESS_KEY_ID,
                aws_secret_access_key=settings.R2_SECRET_ACCESS_KEY,
                config=Config(signature_version='s3v4'),
                region_name='auto'
            )
            self._bucket_name = settings.R2_BUCKET_NAME
            
        elif self.backend == 'b2':
            self._client = boto3.client(
                's3',
                endpoint_url=settings.B2_ENDPOINT_URL,
                aws_access_key_id=settings.B2_APPLICATION_KEY_ID,
                aws_secret_access_key=settings.B2_APPLICATION_KEY,
                config=Config(signature_version='s3v4')
            )
            self._bucket_name = settings.B2_BUCKET_NAME
            
        elif self.backend == 'minio':
            self._client = boto3.client(
                's3',
                endpoint_url=settings.MINIO_ENDPOINT_URL,
                aws_access_key_id=settings.MINIO_ACCESS_KEY,
                aws_secret_access_key=settings.MINIO_SECRET_KEY,
                config=Config(signature_version='s3v4'),
                use_ssl=settings.MINIO_USE_SSL
            )
            self._bucket_name = settings.MINIO_BUCKET_NAME
            
        else:
            raise ValueError(f"Unsupported storage backend: {self.backend}")
        
        logger.info(f"Storage service initialized with backend: {self.backend}")
    
    @property
    def client(self):
        """Get S3 client"""
        if not self._initialized:
            self._initialize_client()
            self._initialized = True
        return self._client
    
    @property
    def bucket_name(self):
        """Get bucket name"""
        return self._bucket_name
    
    def generate_presigned_url(self, key, expires_in=3600, method='get_object'):
        """
        Generate presigned URL for upload or download
        
        Args:
            key: Object key
            expires_in: URL expiry time in seconds
            method: boto3 method ('put_object' for upload, 'get_object' for download)
        
        Returns:
            Presigned URL string
        """
        try:
            url = self.client.generate_presigned_url(
                method,
                Params={'Bucket': self.bucket_name, 'Key': key},
                ExpiresIn=expires_in
            )
            return url
        except ClientError as e:
            logger.error(f"Error generating presigned URL: {e}")
            raise
    
    def generate_presigned_post(self, key, fields=None, conditions=None, expires_in=3600):
        """
        Generate presigned POST for browser uploads
        
        Args:
            key: Object key
            fields: Additional fields for the form
            conditions: Upload conditions
            expires_in: URL expiry time in seconds
        
        Returns:
            Dictionary with 'url' and 'fields'
        """
        try:
            response = self.client.generate_presigned_post(
                Bucket=self.bucket_name,
                Key=key,
                Fields=fields,
                Conditions=conditions,
                ExpiresIn=expires_in
            )
            return response
        except ClientError as e:
            logger.error(f"Error generating presigned POST: {e}")
            raise
    
    def initiate_multipart_upload(self, key, content_type='application/octet-stream'):
        """
        Initiate multipart upload
        
        Args:
            key: Object key
            content_type: Content type
        
        Returns:
            Upload ID
        """
        try:
            response = self.client.create_multipart_upload(
                Bucket=self.bucket_name,
                Key=key,
                ContentType=content_type
            )
            return response['UploadId']
        except ClientError as e:
            logger.error(f"Error initiating multipart upload: {e}")
            raise
    
    def generate_multipart_presigned_urls(self, key, upload_id, parts=1, expires_in=3600):
        """
        Generate presigned URLs for multipart upload parts
        
        Args:
            key: Object key
            upload_id: Multipart upload ID
            parts: Number of parts
            expires_in: URL expiry time in seconds
        
        Returns:
            List of presigned URLs for each part
        """
        try:
            urls = []
            for part_number in range(1, parts + 1):
                url = self.client.generate_presigned_url(
                    'upload_part',
                    Params={
                        'Bucket': self.bucket_name,
                        'Key': key,
                        'UploadId': upload_id,
                        'PartNumber': part_number
                    },
                    ExpiresIn=expires_in
                )
                urls.append({
                    'partNumber': part_number,
                    'url': url
                })
            return urls
        except ClientError as e:
            logger.error(f"Error generating multipart presigned URLs: {e}")
            raise
    
    def complete_multipart_upload(self, key, upload_id, parts):
        """
        Complete multipart upload
        
        Args:
            key: Object key
            upload_id: Multipart upload ID
            parts: List of parts with ETag
                Example: [{'PartNumber': 1, 'ETag': 'etag1'}, ...]
        
        Returns:
            Response from S3
        """
        try:
            response = self.client.complete_multipart_upload(
                Bucket=self.bucket_name,
                Key=key,
                UploadId=upload_id,
                MultipartUpload={'Parts': parts}
            )
            return response
        except ClientError as e:
            logger.error(f"Error completing multipart upload: {e}")
            raise
    
    def abort_multipart_upload(self, key, upload_id):
        """Abort multipart upload"""
        try:
            self.client.abort_multipart_upload(
                Bucket=self.bucket_name,
                Key=key,
                UploadId=upload_id
            )
        except ClientError as e:
            logger.error(f"Error aborting multipart upload: {e}")
            raise
    
    def delete_object(self, key):
        """Delete object from storage"""
        try:
            self.client.delete_object(
                Bucket=self.bucket_name,
                Key=key
            )
        except ClientError as e:
            logger.error(f"Error deleting object: {e}")
            raise
    
    def object_exists(self, key):
        """Check if object exists"""
        try:
            self.client.head_object(
                Bucket=self.bucket_name,
                Key=key
            )
            return True
        except ClientError:
            return False
    
    def get_object_metadata(self, key):
        """Get object metadata"""
        try:
            response = self.client.head_object(
                Bucket=self.bucket_name,
                Key=key
            )
            return {
                'size': response['ContentLength'],
                'content_type': response['ContentType'],
                'last_modified': response['LastModified'],
                'etag': response['ETag']
            }
        except ClientError as e:
            logger.error(f"Error getting object metadata: {e}")
            return None
    
    def download_file(self, key, local_path):
        """
        Download file from storage to local path
        
        Args:
            key: S3 object key
            local_path: Local file path to save
        
        Returns:
            True if successful, False otherwise
        """
        try:
            import os
            
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(local_path), exist_ok=True)
            
            # Download file
            self.client.download_file(
                Bucket=self.bucket_name,
                Key=key,
                Filename=local_path
            )
            
            logger.info(f"✅ Downloaded {key} to {local_path} ({os.path.getsize(local_path)} bytes)")
            return True
            
        except ClientError as e:
            logger.error(f"❌ Error downloading file {key}: {e}")
            return False
        except Exception as e:
            logger.error(f"❌ Unexpected error downloading {key}: {e}")
            return False
    
    def upload_file(self, local_path, key, content_type=None, metadata=None):
        """
        Upload file from local path to storage
        
        Args:
            local_path: Local file path
            key: S3 object key
            content_type: Optional content type (e.g., 'video/mp4')
            metadata: Optional metadata dict
        
        Returns:
            True if successful, False otherwise
        """
        try:
            import os
            
            if not os.path.exists(local_path):
                logger.error(f"❌ Local file does not exist: {local_path}")
                return False
            
            # Prepare extra args
            extra_args = {}
            if content_type:
                extra_args['ContentType'] = content_type
            if metadata:
                extra_args['Metadata'] = metadata
            
            # Get file size
            file_size = os.path.getsize(local_path)
            
            # Upload file
            self.client.upload_file(
                Filename=local_path,
                Bucket=self.bucket_name,
                Key=key,
                ExtraArgs=extra_args if extra_args else None
            )
            
            logger.info(f"✅ Uploaded {local_path} to {key} ({file_size} bytes)")
            return True
            
        except ClientError as e:
            logger.error(f"❌ Error uploading file {local_path}: {e}")
            return False
        except Exception as e:
            logger.error(f"❌ Unexpected error uploading {local_path}: {e}")
            return False
    
    def upload_directory(self, local_dir, key_prefix):
        """
        Upload entire directory to storage
        
        Args:
            local_dir: Local directory path
            key_prefix: S3 key prefix (folder path)
        
        Returns:
            List of uploaded keys
        """
        import os
        
        uploaded_keys = []
        
        try:
            for root, dirs, files in os.walk(local_dir):
                for file in files:
                    local_path = os.path.join(root, file)
                    relative_path = os.path.relpath(local_path, local_dir)
                    key = f"{key_prefix}/{relative_path}".replace('\\', '/')
                    
                    if self.upload_file(local_path, key):
                        uploaded_keys.append(key)
            
            logger.info(f"✅ Uploaded {len(uploaded_keys)} files from {local_dir}")
            return uploaded_keys
            
        except Exception as e:
            logger.error(f"❌ Error uploading directory {local_dir}: {e}")
            return uploaded_keys
    
    def get_public_url(self, key):
        """
        Get public URL for object
        
        Args:
            key: S3 object key
        
        Returns:
            Public URL string
        """
        try:
            # For Cloudflare R2 with custom domain
            if self.backend == 'r2' and hasattr(settings, 'R2_PUBLIC_URL') and settings.R2_PUBLIC_URL:
                return f"{settings.R2_PUBLIC_URL}/{key}"
            
            # For other backends, generate presigned URL (valid for 7 days)
            return self.generate_presigned_url(key, expires_in=604800)
            
        except Exception as e:
            logger.error(f"❌ Error getting public URL for {key}: {e}")
            return None


# Singleton instance
storage_service = StorageService()

