"""
Serializers for highlights
"""
from rest_framework import serializers
from .models import Highlight
from apps.players.serializers import PlayerListSerializer


class HighlightSerializer(serializers.ModelSerializer):
    """Full highlight serializer"""
    
    players_info = PlayerListSerializer(source='players', many=True, read_only=True)
    duration = serializers.IntegerField(read_only=True)
    formatted_timestamp = serializers.CharField(read_only=True)
    
    class Meta:
        model = Highlight
        fields = [
            'id',
            'match',
            'title',
            'type',
            'description',
            'timestamp_start',
            'timestamp_end',
            'duration',
            'formatted_timestamp',
            'video_url',
            'thumbnail',
            'players',
            'players_info',
            'is_free',
            'price',
            'created_at',
            'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'duration', 'formatted_timestamp']


class HighlightCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating highlights"""
    
    class Meta:
        model = Highlight
        fields = [
            'match',
            'title',
            'type',
            'description',
            'timestamp_start',
            'timestamp_end',
            'video_url',
            'thumbnail',
            'players',
            'is_free',
            'price'
        ]
    
    def validate(self, data):
        """Validate timestamp range"""
        if data['timestamp_end'] <= data['timestamp_start']:
            raise serializers.ValidationError(
                "End timestamp must be greater than start timestamp"
            )
        return data






