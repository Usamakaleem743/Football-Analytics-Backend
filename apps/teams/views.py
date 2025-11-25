"""
Team views
"""
from rest_framework import viewsets, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from .models import Team
from .serializers import TeamSerializer, TeamCreateSerializer, TeamListSerializer
from apps.players.serializers import PlayerSerializer
from apps.matches.serializers import MatchListSerializer
from apps.analytics.serializers import TeamStatsSerializer
from config.exceptions import success_response


class TeamViewSet(viewsets.ModelViewSet):
    """Team viewset"""
    
    queryset = Team.objects.all()
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'league']
    ordering_fields = ['name', 'created_at']
    ordering = ['name']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return TeamListSerializer
        elif self.action == 'create':
            return TeamCreateSerializer
        return TeamSerializer
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
    
    @action(detail=True, methods=['get'])
    def players(self, request, pk=None):
        """Get team players"""
        team = self.get_object()
        players = team.players.all()
        serializer = PlayerSerializer(players, many=True)
        return Response(success_response(serializer.data))
    
    @action(detail=True, methods=['get'])
    def matches(self, request, pk=None):
        """Get team matches"""
        team = self.get_object()
        matches = team.matches.all().order_by('-date')
        serializer = MatchListSerializer(matches, many=True)
        return Response(success_response(serializer.data))
    
    @action(detail=True, methods=['get'])
    def stats(self, request, pk=None):
        """Get team statistics"""
        team = self.get_object()
        match_id = request.query_params.get('match_id')
        
        if match_id:
            stats = team.stats.filter(match_id=match_id).first()
            if not stats:
                return Response(success_response({}))
            serializer = TeamStatsSerializer(stats)
            return Response(success_response(serializer.data))
        
        stats = team.stats.all()
        serializer = TeamStatsSerializer(stats, many=True)
        return Response(success_response(serializer.data))
