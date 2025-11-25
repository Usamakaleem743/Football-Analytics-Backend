"""
Analytics views
"""
from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.conf import settings
from .models import PlayerStats, TeamStats
from .serializers import (
    PlayerStatsSerializer, 
    TeamStatsSerializer,
    PlayerStatsCreateSerializer,
    TeamStatsCreateSerializer
)
from config.exceptions import success_response


class IsAdminUser(IsAuthenticated):
    """Permission class that checks if user is admin"""
    
    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        
        # Allow GET, HEAD, OPTIONS for all authenticated users
        if request.method in ['GET', 'HEAD', 'OPTIONS']:
            return True
        
        # Only allow POST, PUT, PATCH, DELETE for admins
        return request.user.role == 'admin'


class PlayerStatsViewSet(viewsets.ModelViewSet):
    """Player statistics viewset"""
    
    queryset = PlayerStats.objects.all().select_related('player', 'match')
    serializer_class = PlayerStatsSerializer
    permission_classes = [IsAdminUser]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['player', 'match']
    ordering = ['-match__date']
    
    def get_serializer_class(self):
        """Use different serializers for create/update vs read"""
        if self.action in ['create', 'update', 'partial_update']:
            return PlayerStatsCreateSerializer
        return PlayerStatsSerializer
    
    def create(self, request, *args, **kwargs):
        """Create player stats (admin only)"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        
        # Return with full serializer
        instance = serializer.instance
        return Response(
            success_response(PlayerStatsSerializer(instance).data),
            status=status.HTTP_201_CREATED
        )
    
    def list(self, request, *args, **kwargs):
        """List player stats with analytics feature check"""
        if not settings.ENABLE_ANALYTICS:
            return Response({
                'success': False,
                'message': 'Analytics feature is not enabled. Upgrade to access player statistics.',
                'feature': 'analytics',
                'enabled': False
            }, status=403)
        
        return super().list(request, *args, **kwargs)
    
    @action(detail=False, methods=['get'])
    def export(self, request):
        """Export player statistics"""
        if not settings.ENABLE_EXPORTS:
            return Response({
                'success': False,
                'message': 'Export feature is not enabled. Upgrade to access exports.',
                'feature': 'exports',
                'enabled': False
            }, status=403)
        
        export_format = request.query_params.get('format', 'csv')
        player_id = request.query_params.get('player_id')
        
        if not player_id:
            return Response(
                {'success': False, 'message': 'player_id is required'},
                status=400
            )
        
        # TODO: Implement actual export logic
        return Response(success_response({
            'message': 'Export started',
            'format': export_format,
            'download_url': f'/exports/player_{player_id}_stats.{export_format}'
        }))


class TeamStatsViewSet(viewsets.ModelViewSet):
    """Team statistics viewset"""
    
    queryset = TeamStats.objects.all().select_related('team', 'match')
    serializer_class = TeamStatsSerializer
    permission_classes = [IsAdminUser]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['team', 'match']
    ordering = ['-match__date']
    
    def get_serializer_class(self):
        """Use different serializers for create/update vs read"""
        if self.action in ['create', 'update', 'partial_update']:
            return TeamStatsCreateSerializer
        return TeamStatsSerializer
    
    def create(self, request, *args, **kwargs):
        """Create team stats (admin only)"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        
        # Return with full serializer
        instance = serializer.instance
        return Response(
            success_response(TeamStatsSerializer(instance).data),
            status=status.HTTP_201_CREATED
        )
    
    def list(self, request, *args, **kwargs):
        """List team stats with analytics feature check"""
        if not settings.ENABLE_ANALYTICS:
            return Response({
                'success': False,
                'message': 'Analytics feature is not enabled. Upgrade to access team statistics.',
                'feature': 'analytics',
                'enabled': False
            }, status=403)
        
        return super().list(request, *args, **kwargs)
    
    @action(detail=False, methods=['get'])
    def export(self, request):
        """Export team statistics"""
        if not settings.ENABLE_EXPORTS:
            return Response({
                'success': False,
                'message': 'Export feature is not enabled. Upgrade to access exports.',
                'feature': 'exports',
                'enabled': False
            }, status=403)
        
        export_format = request.query_params.get('format', 'csv')
        team_id = request.query_params.get('team_id')
        
        if not team_id:
            return Response(
                {'success': False, 'message': 'team_id is required'},
                status=400
            )
        
        # TODO: Implement actual export logic
        return Response(success_response({
            'message': 'Export started',
            'format': export_format,
            'download_url': f'/exports/team_{team_id}_stats.{export_format}'
        }))


class FeatureFlagsView(viewsets.ViewSet):
    """Feature flags viewset"""
    
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'], url_path='enabled')
    def get_enabled(self, request):
        """Get enabled features for current user"""
        return Response(success_response({
            'analytics': settings.ENABLE_ANALYTICS,
            'aiEnhancements': settings.ENABLE_AI_ENHANCEMENTS,
            'exports': settings.ENABLE_EXPORTS,
        }))
