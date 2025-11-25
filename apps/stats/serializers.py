"""
Serializers for statistics
"""
from rest_framework import serializers
from .models import PlayerMatchStats
from apps.players.serializers import PlayerListSerializer
from apps.matches.serializers import MatchListSerializer


class PlayerMatchStatsSerializer(serializers.ModelSerializer):
    """Full player match statistics serializer"""
    
    player_info = PlayerListSerializer(source='player', read_only=True)
    match_info = MatchListSerializer(source='match', read_only=True)
    shot_accuracy = serializers.FloatField(read_only=True)
    
    class Meta:
        model = PlayerMatchStats
        fields = [
            'id',
            'player',
            'player_info',
            'match',
            'match_info',
            'goals',
            'assists',
            'shots',
            'shots_on_target',
            'shot_accuracy',
            'distance_covered',
            'sprints',
            'max_speed',
            'tackles',
            'interceptions',
            'clearances',
            'yellow_cards',
            'red_cards',
            'fouls_committed',
            'minutes_played',
            'rating',
            'created_at',
            'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'shot_accuracy']


class PlayerMatchStatsCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating/updating stats"""
    
    class Meta:
        model = PlayerMatchStats
        fields = [
            'player',
            'match',
            'goals',
            'assists',
            'shots',
            'shots_on_target',
            'distance_covered',
            'sprints',
            'max_speed',
            'tackles',
            'interceptions',
            'clearances',
            'yellow_cards',
            'red_cards',
            'fouls_committed',
            'minutes_played',
            'rating'
        ]


class PlayerCareerStatsSerializer(serializers.Serializer):
    """Aggregated career statistics for a player"""
    
    total_matches = serializers.IntegerField()
    total_goals = serializers.IntegerField()
    total_assists = serializers.IntegerField()
    total_minutes = serializers.IntegerField()
    total_yellow_cards = serializers.IntegerField()
    total_red_cards = serializers.IntegerField()
    average_rating = serializers.FloatField()
    total_distance = serializers.FloatField()






