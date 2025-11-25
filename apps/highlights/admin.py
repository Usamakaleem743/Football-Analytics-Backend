from django.contrib import admin
from .models import Highlight


@admin.register(Highlight)
class HighlightAdmin(admin.ModelAdmin):
    list_display = [
        'title',
        'match',
        'type',
        'formatted_timestamp',
        'duration',
        'is_free',
        'created_at'
    ]
    list_filter = ['type', 'is_free', 'match__date']
    search_fields = ['title', 'description', 'match__opponent_name']
    filter_horizontal = ['players']
    readonly_fields = ['created_at', 'updated_at', 'duration', 'formatted_timestamp']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('match', 'title', 'type', 'description')
        }),
        ('Timing', {
            'fields': ('timestamp_start', 'timestamp_end', 'duration', 'formatted_timestamp')
        }),
        ('Media', {
            'fields': ('video_url', 'thumbnail')
        }),
        ('Players', {
            'fields': ('players',)
        }),
        ('Monetization', {
            'fields': ('is_free', 'price'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )






