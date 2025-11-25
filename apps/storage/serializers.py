"""
Storage serializers
"""
from rest_framework import serializers
from .models import StorageObject, PresignedUpload


class StorageObjectSerializer(serializers.ModelSerializer):
    """Storage object serializer"""
    
    uploaded_by_name = serializers.CharField(source='uploaded_by.full_name', read_only=True)
    is_expired = serializers.SerializerMethodField()
    
    class Meta:
        model = StorageObject
        fields = ['id', 'key', 'bucket', 'type', 'status', 'file_name', 'file_size',
                  'content_type', 'metadata', 'uploaded_by', 'uploaded_by_name', 'expires_at',
                  'is_expired', 'created_at', 'updated_at', 'deleted_at']
        read_only_fields = ['id', 'created_at', 'updated_at', 'deleted_at']
    
    def get_is_expired(self, obj):
        if not obj.expires_at:
            return False
        from django.utils import timezone
        return timezone.now() > obj.expires_at


class PresignedUploadSerializer(serializers.ModelSerializer):
    """Presigned upload serializer"""
    
    is_expired = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = PresignedUpload
        fields = ['id', 'key', 'upload_id', 'file_name', 'file_size', 'content_type',
                  'user', 'used', 'expires_at', 'is_expired', 'created_at']
        read_only_fields = ['id', 'upload_id', 'used', 'expires_at', 'created_at']


class PresignedUploadRequestSerializer(serializers.Serializer):
    """Serializer for presigned upload requests"""
    
    file_name = serializers.CharField(max_length=255)
    file_size = serializers.IntegerField(min_value=1)
    content_type = serializers.CharField(max_length=100)
    bucket = serializers.CharField(max_length=100, required=False)


class MultipartUploadInitSerializer(serializers.Serializer):
    """Serializer for multipart upload initialization"""
    
    file_name = serializers.CharField(max_length=255)
    content_type = serializers.CharField(max_length=100)
    file_size = serializers.IntegerField(min_value=1)


class MultipartUploadCompleteSerializer(serializers.Serializer):
    """Serializer for completing multipart upload"""
    
    upload_id = serializers.CharField()
    key = serializers.CharField()
    parts = serializers.ListField(
        child=serializers.DictField(
            child=serializers.CharField()
        )
    )


class SignedUrlRequestSerializer(serializers.Serializer):
    """Serializer for signed URL requests"""
    
    key = serializers.CharField(max_length=500)
    expires_in = serializers.IntegerField(default=3600, min_value=60, max_value=86400)







