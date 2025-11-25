"""
Gallery serializers
"""
from rest_framework import serializers
from .models import GalleryItem, Highlight, Photo, ContentGenerationJob


class GalleryItemSerializer(serializers.ModelSerializer):
    """Gallery item serializer"""
    
    player_name = serializers.CharField(source='player.full_name', read_only=True)
    match_info = serializers.SerializerMethodField()
    is_expired = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = GalleryItem
        fields = ['id', 'match', 'match_info', 'object_key', 'type', 'subject', 'category',
                  'player', 'player_name', 'thumbnail_url', 'url', 'expires_at', 'share_score',
                  'duration', 'width', 'height', 'ai_enhancement', 'is_expired', 'created_at']
        read_only_fields = ['id', 'url', 'expires_at', 'created_at']
    
    def get_match_info(self, obj):
        return {
            'id': str(obj.match.id),
            'team': obj.match.team.name,
            'opponent': obj.match.opponent_name,
            'date': obj.match.date
        }


class HighlightSerializer(serializers.ModelSerializer):
    """Highlight serializer"""
    
    player_name = serializers.CharField(source='player.full_name', read_only=True)
    match_info = serializers.SerializerMethodField()
    
    class Meta:
        model = Highlight
        fields = ['id', 'match', 'match_info', 'event', 'player', 'player_name', 'title',
                  'description', 's3_key', 'hls_url', 'thumbnail_url', 'duration', 'start_time',
                  'end_time', 'share_token', 'view_count', 'created_at']
        read_only_fields = ['id', 'share_token', 'view_count', 'created_at']
    
    def get_match_info(self, obj):
        return {
            'id': str(obj.match.id),
            'team': obj.match.team.name,
            'opponent': obj.match.opponent_name,
            'date': obj.match.date
        }


class HighlightCreateSerializer(serializers.ModelSerializer):
    """Highlight create serializer"""
    
    class Meta:
        model = Highlight
        fields = ['match', 'event', 'player', 'title', 'description', 'start_time', 'end_time']


class PhotoSerializer(serializers.ModelSerializer):
    """Photo serializer"""
    
    player_name = serializers.CharField(source='player.full_name', read_only=True)
    match_info = serializers.SerializerMethodField()
    
    class Meta:
        model = Photo
        fields = ['id', 'match', 'match_info', 'event', 'player', 'player_name', 's3_key',
                  'url', 'thumbnail_url', 'width', 'height', 'crop_ratio', 'ai_enhancement',
                  'created_at']
        read_only_fields = ['id', 'created_at']
    
    def get_match_info(self, obj):
        return {
            'id': str(obj.match.id),
            'team': obj.match.team.name,
            'opponent': obj.match.opponent_name,
            'date': obj.match.date
        }


class ContentGenerationJobSerializer(serializers.ModelSerializer):
    """Content generation job serializer"""
    
    match_info = serializers.SerializerMethodField()
    
    class Meta:
        model = ContentGenerationJob
        fields = ['id', 'match', 'match_info', 'job_type', 'status', 'progress', 'result',
                  'error', 'celery_task_id', 'created_at', 'updated_at', 'completed_at']
        read_only_fields = ['id', 'status', 'progress', 'result', 'error', 'celery_task_id',
                           'created_at', 'updated_at', 'completed_at']
    
    def get_match_info(self, obj):
        return {
            'id': str(obj.match.id),
            'team': obj.match.team.name,
            'date': obj.match.date
        }


class ContentGenerationRequestSerializer(serializers.Serializer):
    """Serializer for content generation requests"""
    
    types = serializers.MultipleChoiceField(
        choices=['highlights', 'reels', 'photos', 'all'],
        default=['all']
    )







