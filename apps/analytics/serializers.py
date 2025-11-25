"""
Analytics serializers
"""
from rest_framework import serializers
from .models import PlayerStats, TeamStats


class PlayerStatsCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating player statistics"""
    
    class Meta:
        model = PlayerStats
        fields = ['player', 'match', 'minutes_played', 'involvement_count', 
                  'distance_covered', 'sprints', 'top_speed',
                  'goals', 'assists', 'shots', 'shots_on_target', 'passes', 'pass_accuracy']
    
    def validate(self, data):
        """Check if stats already exist for this player-match combination"""
        if PlayerStats.objects.filter(player=data['player'], match=data['match']).exists():
            raise serializers.ValidationError(
                "Statistics already exist for this player in this match. Use update instead."
            )
        return data


class TeamStatsCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating team statistics"""
    
    class Meta:
        model = TeamStats
        fields = ['team', 'match', 'final_third_entries', 'possession_proxy', 
                  'total_passes', 'pass_accuracy', 'shots', 'shots_on_target', 
                  'corners', 'fouls', 'offsides']
    
    def validate(self, data):
        """Check if stats already exist for this team-match combination"""
        if TeamStats.objects.filter(team=data['team'], match=data['match']).exists():
            raise serializers.ValidationError(
                "Statistics already exist for this team in this match. Use update instead."
            )
        return data


class PlayerStatsSerializer(serializers.ModelSerializer):
    """Player statistics serializer"""
    
    player_name = serializers.CharField(source='player.full_name', read_only=True)
    player_details = serializers.SerializerMethodField()
    match_info = serializers.SerializerMethodField()
    
    class Meta:
        model = PlayerStats
        fields = ['id', 'player', 'player_name', 'player_details', 'match', 'match_info', 'minutes_played', 
                  'involvement_count', 'heatmap_url', 'distance_covered', 'sprints', 'top_speed',
                  'goals', 'assists', 'shots', 'shots_on_target', 'passes', 'pass_accuracy',
                  'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_player_details(self, obj):
        """Return player details including ID, name, and jersey number"""
        return {
            'id': str(obj.player.id),
            'full_name': obj.player.full_name,
            'jersey_number': obj.player.jersey_number if hasattr(obj.player, 'jersey_number') else None,
        }
    
    def get_match_info(self, obj):
        return {
            'id': str(obj.match.id),
            'date': obj.match.date,
            'opponent': obj.match.opponent_name
        }


class TeamStatsSerializer(serializers.ModelSerializer):
    """Team statistics serializer"""
    
    team_name = serializers.CharField(source='team.name', read_only=True)
    match_info = serializers.SerializerMethodField()
    
    class Meta:
        model = TeamStats
        fields = ['id', 'team', 'team_name', 'match', 'match_info', 'heatmap_url', 'shot_map_url',
                  'final_third_entries', 'possession_proxy', 'total_passes', 'pass_accuracy',
                  'shots', 'shots_on_target', 'corners', 'fouls', 'offsides',
                  'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_match_info(self, obj):
        return {
            'id': str(obj.match.id),
            'date': obj.match.date,
            'opponent': obj.match.opponent_name
        }



