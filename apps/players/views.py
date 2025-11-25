"""
Player views
"""
from rest_framework import viewsets, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from .models import Player, PlayerParticipation
from .serializers import PlayerSerializer, PlayerCreateSerializer, PlayerUpdateSerializer, PlayerListSerializer, PlayerParticipationSerializer
from apps.matches.serializers import MatchListSerializer
from apps.analytics.serializers import PlayerStatsSerializer
from apps.gallery.serializers import HighlightSerializer
from config.exceptions import success_response


class PlayerViewSet(viewsets.ModelViewSet):
    """Player viewset"""
    
    queryset = Player.objects.all().select_related('team')
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['team', 'position']
    search_fields = ['first_name', 'last_name', 'jersey_number']
    ordering_fields = ['first_name', 'last_name', 'jersey_number', 'created_at']
    ordering = ['team', 'jersey_number']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return PlayerListSerializer
        elif self.action == 'create':
            return PlayerCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return PlayerUpdateSerializer
        return PlayerSerializer
    
    def update(self, request, *args, **kwargs):
        """Override update to return full player data"""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        
        # Return full player data using PlayerSerializer
        output_serializer = PlayerSerializer(instance)
        return Response(success_response(output_serializer.data))
    
    def partial_update(self, request, *args, **kwargs):
        """Override partial_update to use update method"""
        kwargs['partial'] = True
        return self.update(request, *args, **kwargs)
    
    @action(detail=True, methods=['get'])
    def matches(self, request, pk=None):
        """Get player matches"""
        player = self.get_object()
        participations = player.participations.all().select_related('match')
        matches = [p.match for p in participations]
        serializer = MatchListSerializer(matches, many=True)
        return Response(success_response(serializer.data))
    
    @action(detail=True, methods=['get'])
    def stats(self, request, pk=None):
        """Get player statistics"""
        player = self.get_object()
        match_id = request.query_params.get('match_id')
        
        if match_id:
            stats = player.stats.filter(match_id=match_id).first()
            if not stats:
                return Response(success_response({}))
            serializer = PlayerStatsSerializer(stats)
            return Response(success_response(serializer.data))
        
        stats = player.stats.all()
        serializer = PlayerStatsSerializer(stats, many=True)
        return Response(success_response(serializer.data))
    
    @action(detail=True, methods=['get'])
    def highlights(self, request, pk=None):
        """Get player highlights"""
        player = self.get_object()
        highlights = player.highlights.all().order_by('-created_at')
        serializer = HighlightSerializer(highlights, many=True)
        return Response(success_response(serializer.data))
    
    @action(detail=True, methods=['get'])
    def heatmap(self, request, pk=None):
        """Get player heatmap data"""
        player = self.get_object()
        match_id = request.query_params.get('match_id')
        
        if not match_id:
            return Response(
                {'success': False, 'message': 'match_id is required'},
                status=400
            )
        
        stats = player.stats.filter(match_id=match_id).first()
        if not stats or not stats.heatmap_url:
            return Response(success_response({}))
        
        return Response(success_response({'heatmap_url': stats.heatmap_url}))


class PlayerParticipationViewSet(viewsets.ModelViewSet):
    """Player participation viewset"""
    
    queryset = PlayerParticipation.objects.all().select_related('player', 'match', 'team')
    serializer_class = PlayerParticipationSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['match', 'player', 'team', 'acknowledged']
