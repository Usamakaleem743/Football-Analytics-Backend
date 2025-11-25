from django.contrib import admin
from .models import VideoAsset, Track, RosterMap, Wearables


@admin.register(VideoAsset)
class VideoAssetAdmin(admin.ModelAdmin):
    list_display = ('match', 'type', 'angle', 'duration', 'created_at')
    list_filter = ('type', 'created_at')
    search_fields = ('match__team__name', 's3_key')
    readonly_fields = ('id', 'created_at')


@admin.register(Track)
class TrackAdmin(admin.ModelAdmin):
    list_display = ('match', 'track_id', 'created_at')
    search_fields = ('match__team__name', 'track_id')
    readonly_fields = ('id', 'created_at')


@admin.register(RosterMap)
class RosterMapAdmin(admin.ModelAdmin):
    list_display = ('match', 'jersey_number', 'player', 'track', 'confidence')
    list_filter = ('match',)
    search_fields = ('player__first_name', 'player__last_name', 'jersey_number')
    readonly_fields = ('id', 'created_at')


@admin.register(Wearables)
class WearablesAdmin(admin.ModelAdmin):
    list_display = ('match', 'file_name', 'data_format', 'status', 'uploaded_at')
    list_filter = ('status', 'data_format')
    search_fields = ('match__team__name', 'file_name')
    readonly_fields = ('id', 'uploaded_at')
