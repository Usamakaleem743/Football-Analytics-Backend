"""
Storage API views for video upload
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from apps.storage.services import storage_service
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


class StorageViewSet(viewsets.ViewSet):
    """
    ViewSet for storage operations (presigned URLs, multipart upload)
    """
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['post'])
    def presigned_upload_url(self, request):
        """
        Generate presigned URL for direct video upload
        
        POST /api/storage/presigned_upload_url/
        Body: {
            "file_name": "match_video.mp4",
            "file_type": "video/mp4",
            "expires_in": 3600  # optional, seconds
        }
        """
        try:
            file_name = request.data.get('file_name')
            file_type = request.data.get('file_type', 'application/octet-stream')
            expires_in = int(request.data.get('expires_in', settings.PRESIGNED_UPLOAD_EXPIRY_MINUTES * 60))
            
            if not file_name:
                return Response(
                    {'error': 'file_name is required'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Generate S3 key
            import uuid
            from datetime import datetime
            unique_id = uuid.uuid4().hex[:8]
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            s3_key = f"uploads/{request.user.id}/{timestamp}_{unique_id}_{file_name}"
            
            # Generate presigned URL for PUT
            upload_url = storage_service.generate_presigned_url(
                s3_key,
                expires_in=expires_in,
                method='put_object'
            )
            
            return Response({
                'upload_url': upload_url,
                's3_key': s3_key,
                'expires_in': expires_in,
                'instructions': {
                    'method': 'PUT',
                    'headers': {
                        'Content-Type': file_type
                    }
                }
            })
            
        except Exception as e:
            logger.error(f"Error generating presigned upload URL: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=False, methods=['post'])
    def initiate_multipart_upload(self, request):
        """
        Initiate multipart upload for large files
        
        POST /api/storage/initiate_multipart_upload/
        Body: {
            "file_name": "large_video.mp4",
            "file_type": "video/mp4",
            "file_size": 524288000,  # bytes
            "chunk_size": 5242880    # bytes (5MB default)
        }
        """
        try:
            file_name = request.data.get('file_name')
            file_type = request.data.get('file_type', 'application/octet-stream')
            file_size = int(request.data.get('file_size', 0))
            chunk_size = int(request.data.get('chunk_size', 5 * 1024 * 1024))  # 5MB default
            
            if not file_name or not file_size:
                return Response(
                    {'error': 'file_name and file_size are required'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Generate S3 key
            import uuid
            from datetime import datetime
            unique_id = uuid.uuid4().hex[:8]
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            s3_key = f"uploads/{request.user.id}/{timestamp}_{unique_id}_{file_name}"
            
            # Initiate multipart upload
            upload_id = storage_service.initiate_multipart_upload(s3_key, file_type)
            
            # Calculate number of parts
            num_parts = (file_size + chunk_size - 1) // chunk_size
            
            # Generate presigned URLs for each part
            part_urls = storage_service.generate_multipart_presigned_urls(
                s3_key,
                upload_id,
                parts=num_parts,
                expires_in=settings.PRESIGNED_UPLOAD_EXPIRY_MINUTES * 60
            )
            
            return Response({
                'upload_id': upload_id,
                's3_key': s3_key,
                'num_parts': num_parts,
                'chunk_size': chunk_size,
                'part_urls': part_urls,
                'instructions': {
                    'method': 'PUT',
                    'note': 'Upload each part using the provided URLs, then call complete_multipart_upload'
                }
            })
            
        except Exception as e:
            logger.error(f"Error initiating multipart upload: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=False, methods=['post'])
    def complete_multipart_upload(self, request):
        """
        Complete multipart upload
        
        POST /api/storage/complete_multipart_upload/
        Body: {
            "s3_key": "uploads/user_id/...",
            "upload_id": "upload_id_from_initiate",
            "parts": [
                {"PartNumber": 1, "ETag": "etag1"},
                {"PartNumber": 2, "ETag": "etag2"},
                ...
            ]
        }
        """
        try:
            s3_key = request.data.get('s3_key')
            upload_id = request.data.get('upload_id')
            parts = request.data.get('parts', [])
            
            if not s3_key or not upload_id or not parts:
                return Response(
                    {'error': 's3_key, upload_id, and parts are required'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Complete multipart upload
            result = storage_service.complete_multipart_upload(s3_key, upload_id, parts)
            
            return Response({
                'status': 'success',
                's3_key': s3_key,
                'etag': result.get('ETag', ''),
                'location': result.get('Location', '')
            })
            
        except Exception as e:
            logger.error(f"Error completing multipart upload: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=False, methods=['post'])
    def abort_multipart_upload(self, request):
        """
        Abort multipart upload
        
        POST /api/storage/abort_multipart_upload/
        Body: {
            "s3_key": "uploads/user_id/...",
            "upload_id": "upload_id_from_initiate"
        }
        """
        try:
            s3_key = request.data.get('s3_key')
            upload_id = request.data.get('upload_id')
            
            if not s3_key or not upload_id:
                return Response(
                    {'error': 's3_key and upload_id are required'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            storage_service.abort_multipart_upload(s3_key, upload_id)
            
            return Response({
                'status': 'success',
                'message': 'Multipart upload aborted'
            })
            
        except Exception as e:
            logger.error(f"Error aborting multipart upload: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
