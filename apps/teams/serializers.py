"""
Team serializers
"""
from rest_framework import serializers
from .models import Team


class TeamSerializer(serializers.ModelSerializer):
    """Team serializer"""
    
    created_by_name = serializers.CharField(source='created_by.full_name', read_only=True)
    player_count = serializers.SerializerMethodField()
    match_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Team
        fields = ['id', 'name', 'logo', 'league', 'created_by', 'created_by_name', 
                  'player_count', 'match_count', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_by', 'created_at', 'updated_at']
    
    def get_player_count(self, obj):
        return obj.players.count()
    
    def get_match_count(self, obj):
        return obj.matches.count()


class TeamCreateSerializer(serializers.ModelSerializer):
    """Team create serializer"""
    
    class Meta:
        model = Team
        fields = ['name', 'logo', 'league']


class TeamListSerializer(serializers.ModelSerializer):
    """Lightweight team serializer for lists"""
    
    class Meta:
        model = Team
        fields = ['id', 'name', 'logo', 'league']







