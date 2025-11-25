"""
Match serializers
"""
from rest_framework import serializers
from .models import Match, MatchEvent, MatchAcknowledgment, MatchAward
from apps.teams.serializers import TeamListSerializer
from apps.players.serializers import PlayerListSerializer


class MatchEventSerializer(serializers.ModelSerializer):
    """Match event serializer"""
    
    player_name = serializers.CharField(source='player.full_name', read_only=True)
    team_name = serializers.CharField(source='team.name', read_only=True)
    
    class Meta:
        model = MatchEvent
        fields = ['id', 'match', 't_sec', 'label', 'team', 'team_name', 'player', 
                  'player_name', 'source', 'confidence', 'meta', 'created_at']
        read_only_fields = ['id', 'created_at']


class MatchSerializer(serializers.ModelSerializer):
    """Match serializer"""
    
    team_name = serializers.CharField(source='team.name', read_only=True)
    team_details = TeamListSerializer(source='team', read_only=True)
    opponent_team_details = TeamListSerializer(source='opponent_team', read_only=True)
    events = MatchEventSerializer(many=True, read_only=True)
    created_by_name = serializers.CharField(source='created_by.full_name', read_only=True)
    organizer_name = serializers.CharField(source='organizer.full_name', read_only=True)
    
    class Meta:
        model = Match
        fields = ['id', 'team', 'team_name', 'team_details', 'opponent_name', 'opponent_team', 
                  'opponent_team_details', 'home_score', 'away_score', 'is_home_team', 'date', 
                  'location', 'zone', 'status', 'verified', 'home_team_verified', 'away_team_verified',
                  'stitched_asset', 'started_at', 'finished_at', 'created_by', 'created_by_name',
                  'organizer', 'organizer_name', 'events', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_by', 'created_at', 'updated_at']


class MatchCreateSerializer(serializers.ModelSerializer):
    """Match create serializer"""
    
    class Meta:
        model = Match
        fields = ['id', 'team', 'opponent_name', 'opponent_team', 'date', 'location', 'zone', 'is_home_team', 'organizer', 'status', 'created_at']
        read_only_fields = ['id', 'status', 'created_at']


class MatchUpdateSerializer(serializers.ModelSerializer):
    """Match update serializer"""
    
    class Meta:
        model = Match
        fields = ['opponent_name', 'opponent_team', 'home_score', 'away_score', 'date', 
                  'location', 'zone', 'status', 'started_at', 'finished_at']


class MatchListSerializer(serializers.ModelSerializer):
    """Lightweight match serializer for lists"""
    
    team_name = serializers.CharField(source='team.name', read_only=True)
    
    class Meta:
        model = Match
        fields = ['id', 'team', 'team_name', 'opponent_name', 'home_score', 'away_score', 
                  'is_home_team', 'date', 'location', 'status', 'verified', 'created_at']


class MatchAcknowledgmentSerializer(serializers.ModelSerializer):
    """Match acknowledgment serializer"""
    
    class Meta:
        model = MatchAcknowledgment
        fields = ['id', 'match', 'entity_type', 'entity_id', 'acknowledged', 'acknowledged_at', 'created_at']
        read_only_fields = ['id', 'acknowledged_at', 'created_at']


class MatchAwardSerializer(serializers.ModelSerializer):
    """Match award serializer"""
    
    player_name = serializers.CharField(source='player.full_name', read_only=True)
    player_details = PlayerListSerializer(source='player', read_only=True)
    award_type_display = serializers.CharField(source='get_award_type_display', read_only=True)
    assigned_by_name = serializers.CharField(source='assigned_by.full_name', read_only=True)
    
    class Meta:
        model = MatchAward
        fields = ['id', 'match', 'award_type', 'award_type_display', 'player', 'player_name', 
                  'player_details', 'stat_value', 'description', 'assigned_by', 'assigned_by_name',
                  'is_ai_generated', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class MatchAwardCreateSerializer(serializers.ModelSerializer):
    """Create/Update match award"""
    
    class Meta:
        model = MatchAward
        fields = ['award_type', 'player', 'stat_value', 'description', 'is_ai_generated']
        # 'match' and 'assigned_by' are set in the view via serializer.save()

