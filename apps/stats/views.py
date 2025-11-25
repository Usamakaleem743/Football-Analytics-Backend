"""
Views for statistics API
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Sum, Avg, Count
from .models import PlayerMatchStats
from .serializers import (
    PlayerMatchStatsSerializer,
    PlayerMatchStatsCreateSerializer,
    PlayerCareerStatsSerializer
)
from config.exceptions import success_response


class PlayerMatchStatsViewSet(viewsets.ModelViewSet):
    """ViewSet for player match statistics"""
    
    permission_classes = [IsAuthenticated]
    pagination_class = None  # Disable pagination for stats
    
    def get_queryset(self):
        queryset = PlayerMatchStats.objects.select_related('player', 'match').all()
        
        # Filter by player
        player_id = self.request.query_params.get('player', None)
        if player_id:
            queryset = queryset.filter(player_id=player_id)
        
        # Filter by match
        match_id = self.request.query_params.get('match', None)
        if match_id:
            queryset = queryset.filter(match_id=match_id)
        
        return queryset
    
    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return PlayerMatchStatsCreateSerializer
        return PlayerMatchStatsSerializer
    
    def list(self, request, *args, **kwargs):
        """Override list to return success response format"""
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        return Response(success_response(serializer.data))
    
    @action(detail=False, methods=['get'], url_path='career/(?P<player_id>[^/.]+)')
    def career_stats(self, request, player_id=None):
        """Get aggregated career statistics for a player"""
        print(f"🔍 Career stats requested for player: {player_id}")
        
        stats = PlayerMatchStats.objects.filter(player_id=player_id).aggregate(
            total_matches=Count('id'),
            total_goals=Sum('goals'),
            total_assists=Sum('assists'),
            total_minutes=Sum('minutes_played'),
            total_yellow_cards=Sum('yellow_cards'),
            total_red_cards=Sum('red_cards'),
            average_rating=Avg('rating'),
            total_distance=Sum('distance_covered')
        )
        
        print(f"📊 Aggregated stats: {stats}")
        
        # Handle None values
        for key in stats:
            if stats[key] is None:
                if 'average' in key or 'distance' in key:
                    stats[key] = 0.0
                else:
                    stats[key] = 0
        
        serializer = PlayerCareerStatsSerializer(stats)
        print(f"✅ Serialized data: {serializer.data}")
        
        return Response({
            'success': True,
            'data': serializer.data
        })

