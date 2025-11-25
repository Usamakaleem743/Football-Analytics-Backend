"""
Views for highlights API
"""
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import Highlight
from .serializers import HighlightSerializer, HighlightCreateSerializer


class HighlightViewSet(viewsets.ModelViewSet):
    """ViewSet for match highlights"""
    
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = Highlight.objects.prefetch_related('players').select_related('match').all()
        
        # Filter by match
        match_id = self.request.query_params.get('match', None)
        if match_id:
            queryset = queryset.filter(match_id=match_id)
        
        # Filter by type
        highlight_type = self.request.query_params.get('type', None)
        if highlight_type:
            queryset = queryset.filter(type=highlight_type)
        
        # Filter by player
        player_id = self.request.query_params.get('player', None)
        if player_id:
            queryset = queryset.filter(players__id=player_id)
        
        return queryset
    
    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return HighlightCreateSerializer
        return HighlightSerializer






