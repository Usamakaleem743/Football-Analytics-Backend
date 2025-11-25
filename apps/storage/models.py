"""
Storage models for tracking file uploads and management
"""
from django.db import models
from django.utils import timezone
import uuid


class StorageObject(models.Model):
    """Track objects stored in S3-compatible storage"""
    
    TYPE_CHOICES = [
        ('video', 'Video'),
        ('photo', 'Photo'),
        ('document', 'Document'),
        ('data', 'Data File'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('uploading', 'Uploading'),
        ('uploaded', 'Uploaded'),
        ('processing', 'Processing'),
        ('ready', 'Ready'),
        ('failed', 'Failed'),
        ('deleted', 'Deleted'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    key = models.CharField(max_length=500, unique=True, help_text='Storage key/path')
    bucket = models.CharField(max_length=100)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    file_name = models.CharField(max_length=255)
    file_size = models.BigIntegerField(help_text='Size in bytes')
    content_type = models.CharField(max_length=100)
    
    metadata = models.JSONField(default=dict, blank=True)
    
    uploaded_by = models.ForeignKey('users.User', on_delete=models.SET_NULL, null=True, related_name='uploaded_files')
    
    expires_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'storage_objects'
        verbose_name = 'Storage Object'
        verbose_name_plural = 'Storage Objects'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['key']),
            models.Index(fields=['status']),
            models.Index(fields=['expires_at']),
        ]
    
    def __str__(self):
        return f"{self.file_name} ({self.type})"


class PresignedUpload(models.Model):
    """Track presigned upload requests"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    key = models.CharField(max_length=500)
    upload_id = models.CharField(max_length=200, blank=True, null=True, help_text='Multipart upload ID')
    
    file_name = models.CharField(max_length=255)
    file_size = models.BigIntegerField()
    content_type = models.CharField(max_length=100)
    
    user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='presigned_uploads')
    
    used = models.BooleanField(default=False)
    expires_at = models.DateTimeField()
    
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        db_table = 'presigned_uploads'
        verbose_name = 'Presigned Upload'
        verbose_name_plural = 'Presigned Uploads'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Upload: {self.file_name}"
    
    def is_expired(self):
        return timezone.now() > self.expires_at
