"""
Player serializers
"""
from rest_framework import serializers
from .models import Player, PlayerParticipation
from apps.teams.serializers import TeamListSerializer


class PlayerSerializer(serializers.ModelSerializer):
    """Player serializer"""
    
    full_name = serializers.CharField(read_only=True)
    team_name = serializers.CharField(source='team.name', read_only=True)
    team_details = TeamListSerializer(source='team', read_only=True)
    
    class Meta:
        model = Player
        fields = ['id', 'user', 'team', 'team_name', 'team_details', 'first_name', 'last_name', 
                  'full_name', 'jersey_number', 'position', 'avatar', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class PlayerCreateSerializer(serializers.ModelSerializer):
    """Player create serializer"""
    
    class Meta:
        model = Player
        fields = ['user', 'team', 'first_name', 'last_name', 'jersey_number', 'position', 'avatar']


class PlayerUpdateSerializer(serializers.ModelSerializer):
    """Player update serializer - allows partial updates"""
    
    first_name = serializers.CharField(required=False)
    last_name = serializers.CharField(required=False)
    
    class Meta:
        model = Player
        fields = ['team', 'first_name', 'last_name', 'jersey_number', 'position', 'avatar']


class PlayerListSerializer(serializers.ModelSerializer):
    """Lightweight player serializer for lists"""
    
    full_name = serializers.CharField(read_only=True)
    
    class Meta:
        model = Player
        fields = ['id', 'user', 'team', 'first_name', 'last_name', 'full_name', 'jersey_number', 'position', 'avatar']


class PlayerParticipationSerializer(serializers.ModelSerializer):
    """Player participation serializer"""
    
    player_name = serializers.CharField(source='player.full_name', read_only=True)
    team_name = serializers.CharField(source='team.name', read_only=True)
    player_details = PlayerListSerializer(source='player', read_only=True)
    
    class Meta:
        model = PlayerParticipation
        fields = ['id', 'match', 'player', 'player_name', 'player_details', 'team', 'team_name', 
                  'jersey_number', 'acknowledged', 'acknowledged_at', 'created_at']
        read_only_fields = ['id', 'acknowledged_at', 'created_at']


