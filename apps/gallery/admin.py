from django.contrib import admin
from .models import GalleryItem, Highlight, Photo, ContentGenerationJob


@admin.register(GalleryItem)
class GalleryItemAdmin(admin.ModelAdmin):
    list_display = ('match', 'type', 'subject', 'category', 'share_score', 'expires_at', 'created_at')
    list_filter = ('type', 'subject', 'category', 'ai_enhancement')
    search_fields = ('match__team__name', 'player__first_name', 'player__last_name')
    readonly_fields = ('id', 'created_at')


@admin.register(Highlight)
class HighlightAdmin(admin.ModelAdmin):
    list_display = ('title', 'match', 'player', 'duration', 'view_count', 'created_at')
    list_filter = ('match', 'created_at')
    search_fields = ('title', 'match__team__name', 'player__first_name')
    readonly_fields = ('id', 'created_at')


@admin.register(Photo)
class PhotoAdmin(admin.ModelAdmin):
    list_display = ('match', 'player', 'width', 'height', 'ai_enhancement', 'created_at')
    list_filter = ('ai_enhancement', 'created_at')
    search_fields = ('match__team__name', 'player__first_name')
    readonly_fields = ('id', 'created_at')


@admin.register(ContentGenerationJob)
class ContentGenerationJobAdmin(admin.ModelAdmin):
    list_display = ('match', 'job_type', 'status', 'progress', 'created_at', 'completed_at')
    list_filter = ('job_type', 'status')
    search_fields = ('match__team__name',)
    readonly_fields = ('id', 'created_at', 'updated_at')
