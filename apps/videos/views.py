"""
Video views
"""
from rest_framework import viewsets, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from .models import VideoAsset, Track, RosterMap, Wearables
from .serializers import VideoAssetSerializer, TrackSerializer, RosterMapSerializer, WearablesSerializer
from config.exceptions import success_response


class VideoAssetViewSet(viewsets.ModelViewSet):
    """Video asset viewset"""
    
    queryset = VideoAsset.objects.all().select_related('match')
    serializer_class = VideoAssetSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['match', 'type', 'angle']
    ordering_fields = ['created_at', 'duration']
    ordering = ['-created_at']
    
    @action(detail=True, methods=['get'])
    def stream(self, request, pk=None):
        """Get video stream URL"""
        video = self.get_object()
        
        if video.hls_url:
            return Response(success_response({'stream_url': video.hls_url}))
        
        return Response(success_response({
            'message': 'Video not yet processed',
            'status': 'processing'
        }))


class TrackViewSet(viewsets.ModelViewSet):
    """Track viewset"""
    
    queryset = Track.objects.all().select_related('match')
    serializer_class = TrackSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['match']


class RosterMapViewSet(viewsets.ModelViewSet):
    """Roster map viewset"""
    
    queryset = RosterMap.objects.all().select_related('match', 'track', 'player')
    serializer_class = RosterMapSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['match', 'jersey_number', 'player']


class WearablesViewSet(viewsets.ModelViewSet):
    """Wearables viewset"""
    
    queryset = Wearables.objects.all().select_related('match')
    serializer_class = WearablesSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['match', 'status', 'data_format']
    ordering = ['-uploaded_at']
    
    @action(detail=False, methods=['post'])
    def validate(self, request):
        """Validate wearables data format"""
        # TODO: Implement validation logic
        return Response(success_response({'valid': True}))
