"""
Video serializers
"""
from rest_framework import serializers
from .models import VideoAsset, Track, RosterMap, Wearables


class VideoAssetSerializer(serializers.ModelSerializer):
    """Video asset serializer"""
    
    match_info = serializers.SerializerMethodField()
    
    class Meta:
        model = VideoAsset
        fields = ['id', 'match', 'match_info', 'type', 'angle', 's3_key', 'hls_url', 
                  'duration', 'offset', 'meta', 'created_at']
        read_only_fields = ['id', 'created_at']
    
    def get_match_info(self, obj):
        if not obj.match:
            return None
        return {
            'id': str(obj.match.id),
            'team': obj.match.team.name if obj.match.team else None,
            'opponent': obj.match.opponent_name,
            'date': str(obj.match.date)
        }
    
    def validate(self, data):
        """Allow YouTube URLs in s3_key field"""
        s3_key = data.get('s3_key', '')
        
        # Check if it's a YouTube URL
        if 'youtube.com' in s3_key or 'youtu.be' in s3_key:
            # It's a YouTube link, store metadata
            if 'meta' not in data:
                data['meta'] = {}
            data['meta']['source'] = 'youtube'
            data['meta']['url'] = s3_key
        
        return data


class TrackSerializer(serializers.ModelSerializer):
    """Track serializer"""
    
    class Meta:
        model = Track
        fields = ['id', 'match', 'track_id', 'meta', 'created_at']
        read_only_fields = ['id', 'created_at']


class RosterMapSerializer(serializers.ModelSerializer):
    """Roster map serializer"""
    
    player_name = serializers.CharField(source='player.full_name', read_only=True)
    track_id_str = serializers.CharField(source='track.track_id', read_only=True)
    
    class Meta:
        model = RosterMap
        fields = ['id', 'match', 'jersey_number', 'track', 'track_id_str', 'player', 
                  'player_name', 'confidence', 'created_at']
        read_only_fields = ['id', 'created_at']


class WearablesSerializer(serializers.ModelSerializer):
    """Wearables serializer"""
    
    match_info = serializers.SerializerMethodField()
    
    class Meta:
        model = Wearables
        fields = ['id', 'match', 'match_info', 'file_name', 'file_size', 'data_format', 
                  'status', 's3_key', 'data', 'uploaded_at']
        read_only_fields = ['id', 'uploaded_at']
    
    def get_match_info(self, obj):
        return {
            'id': str(obj.match.id),
            'team': obj.match.team.name,
            'date': obj.match.date
        }


class VideoUploadSerializer(serializers.Serializer):
    """Serializer for video upload requests"""
    
    file_name = serializers.CharField(max_length=255)
    file_size = serializers.IntegerField(min_value=1)
    content_type = serializers.CharField(max_length=100)
    angle = serializers.IntegerField(required=False, min_value=1, max_value=3)


class VideoSyncSerializer(serializers.Serializer):
    """Serializer for video sync requests"""
    
    offsets = serializers.ListField(
        child=serializers.DictField(child=serializers.FloatField())
    )


class VideoStitchSerializer(serializers.Serializer):
    """Serializer for video stitch requests"""
    
    layout = serializers.ChoiceField(choices=['grid', 'panoramic'], default='grid')
    quality = serializers.ChoiceField(choices=['standard', 'high'], default='standard')


