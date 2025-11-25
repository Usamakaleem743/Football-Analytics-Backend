from django.contrib import admin
from .models import StorageObject, PresignedUpload


@admin.register(StorageObject)
class StorageObjectAdmin(admin.ModelAdmin):
    list_display = ('file_name', 'type', 'status', 'file_size', 'uploaded_by', 'created_at')
    list_filter = ('type', 'status', 'created_at')
    search_fields = ('file_name', 'key')
    readonly_fields = ('id', 'created_at', 'updated_at')


@admin.register(PresignedUpload)
class PresignedUploadAdmin(admin.ModelAdmin):
    list_display = ('file_name', 'user', 'used', 'expires_at', 'created_at')
    list_filter = ('used', 'created_at')
    search_fields = ('file_name', 'key')
    readonly_fields = ('id', 'created_at')
