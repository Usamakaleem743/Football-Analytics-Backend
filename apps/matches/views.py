"""
Match views
"""
from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from .models import Match, MatchEvent, MatchAcknowledgment, MatchAward
from .serializers import (
    MatchSerializer, MatchCreateSerializer, MatchUpdateSerializer,
    MatchListSerializer, MatchEventSerializer, MatchAcknowledgmentSerializer,
    MatchAwardSerializer, MatchAwardCreateSerializer
)
from apps.videos.serializers import VideoAssetSerializer, WearablesSerializer, VideoSyncSerializer, VideoStitchSerializer
from apps.gallery.serializers import GalleryItemSerializer, HighlightSerializer
from config.exceptions import success_response


class MatchViewSet(viewsets.ModelViewSet):
    """Match viewset"""
    
    queryset = Match.objects.all().select_related('team', 'opponent_team', 'created_by')
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['team', 'status', 'verified', 'date']
    search_fields = ['team__name', 'opponent_name', 'location']
    ordering_fields = ['date', 'created_at']
    ordering = ['-date', '-created_at']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return MatchListSerializer
        elif self.action == 'create':
            return MatchCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return MatchUpdateSerializer
        return MatchSerializer
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
    
    @action(detail=True, methods=['get'])
    def videos(self, request, pk=None):
        """Get match videos"""
        match = self.get_object()
        videos = match.video_assets.all().order_by('-created_at')
        serializer = VideoAssetSerializer(videos, many=True)
        return Response(success_response(serializer.data))
    
    @action(detail=True, methods=['post'])
    def upload_video(self, request, pk=None):
        """Upload video to match"""
        match = self.get_object()
        # This will be handled by presigned URLs
        # For now, return success with instructions
        return Response(success_response({
            'message': 'Use /storage/presigned-upload endpoint to get upload URL',
            'match_id': str(match.id)
        }))
    
    @action(detail=True, methods=['get'])
    def wearables(self, request, pk=None):
        """Get match wearables data"""
        match = self.get_object()
        wearables = match.wearables.all().order_by('-uploaded_at')
        serializer = WearablesSerializer(wearables, many=True)
        return Response(success_response(serializer.data))
    
    @action(detail=True, methods=['post'])
    def upload_wearables(self, request, pk=None):
        """Upload wearables data"""
        match = self.get_object()
        # This will be handled by presigned URLs
        return Response(success_response({
            'message': 'Use /storage/presigned-upload endpoint to get upload URL',
            'match_id': str(match.id)
        }))
    
    @action(detail=True, methods=['post'])
    def sync(self, request, pk=None):
        """Sync match videos"""
        match = self.get_object()
        serializer = VideoSyncSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # TODO: Trigger Celery task for video sync
        # For now, just update status
        match.status = 'processing'
        match.save()
        
        return Response(success_response({
            'message': 'Video sync started',
            'match_id': str(match.id),
            'status': match.status
        }))
    
    @action(detail=True, methods=['post'])
    def stitch(self, request, pk=None):
        """Stitch match videos"""
        match = self.get_object()
        serializer = VideoStitchSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # TODO: Trigger Celery task for video stitching
        match.status = 'processing'
        match.save()
        
        return Response(success_response({
            'message': 'Video stitching started',
            'match_id': str(match.id),
            'layout': serializer.validated_data['layout'],
            'quality': serializer.validated_data['quality']
        }))
    
    @action(detail=True, methods=['get'])
    def highlights(self, request, pk=None):
        """Get match highlights"""
        match = self.get_object()
        highlights = match.highlights.all().order_by('-created_at')
        serializer = HighlightSerializer(highlights, many=True)
        return Response(success_response(serializer.data))
    
    @action(detail=True, methods=['get'])
    def events(self, request, pk=None):
        """Get match events"""
        match = self.get_object()
        events = match.events.all().order_by('t_sec')
        serializer = MatchEventSerializer(events, many=True)
        return Response(success_response(serializer.data))
    
    @action(detail=True, methods=['get'])
    def gallery(self, request, pk=None):
        """Get match gallery items"""
        match = self.get_object()
        
        # Filter by query params
        gallery_type = request.query_params.get('type')
        subject = request.query_params.get('subject')
        category = request.query_params.get('category')
        
        gallery_items = match.gallery_items.filter(expires_at__gt=timezone.now())
        
        if gallery_type:
            gallery_items = gallery_items.filter(type=gallery_type)
        if subject:
            gallery_items = gallery_items.filter(subject=subject)
        if category:
            gallery_items = gallery_items.filter(category=category)
        
        gallery_items = gallery_items.order_by('-share_score', '-created_at')
        serializer = GalleryItemSerializer(gallery_items, many=True)
        return Response(success_response(serializer.data))
    
    @action(detail=True, methods=['post'])
    def complete_upload(self, request, pk=None):
        """
        Mark match upload as complete and start processing pipeline
        """
        match = self.get_object()
        
        # Import tasks here to avoid circular imports
        from apps.matches.tasks import process_video_sync, process_video_stitch, generate_match_content
        
        # Check if videos are uploaded
        raw_videos = match.videos.filter(type='raw')
        
        if raw_videos.count() == 0:
            return Response(
                {'success': False, 'message': 'No videos uploaded'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Update match status
        match.status = 'processing'
        match.save()
        
        # Start video processing pipeline (chain tasks)
        # Task 1: Sync videos
        # Task 2: Stitch videos
        # Task 3: Generate content (highlights, photos)
        workflow = chain(
            process_video_sync.s(str(match.id)),
            process_video_stitch.s(str(match.id)),
            generate_match_content.s(str(match.id))
        )
        
        # Execute workflow asynchronously
        workflow.apply_async()
        
        return Response(success_response({
            'message': 'Video processing started',
            'match_id': str(match.id),
            'status': match.status,
            'videos_count': raw_videos.count()
        }))
    
    @action(detail=True, methods=['get', 'post'])
    def awards(self, request, pk=None):
        """Get or create match awards"""
        match = self.get_object()
        
        if request.method == 'GET':
            # Get all awards for this match
            awards = match.awards.all().select_related('player', 'player__user')
            serializer = MatchAwardSerializer(awards, many=True)
            return Response(success_response(serializer.data))
        
        elif request.method == 'POST':
            # Create a new award
            serializer = MatchAwardCreateSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            award = serializer.save(match=match, assigned_by=request.user)
            
            return Response(
                success_response(MatchAwardSerializer(award).data),
                status=status.HTTP_201_CREATED
            )
    
    @action(detail=True, methods=['get'])
    def stats(self, request, pk=None):
        """Get match statistics"""
        match = self.get_object()
        
        # Aggregate stats from player and team stats
        player_stats = match.player_stats.all()
        team_stats = match.team_stats.all()
        
        return Response(success_response({
            'player_stats_count': player_stats.count(),
            'team_stats_count': team_stats.count(),
            'events_count': match.events.count(),
            'videos_count': match.video_assets.count()
        }))


class MatchEventViewSet(viewsets.ModelViewSet):
    """Match event viewset"""
    
    queryset = MatchEvent.objects.all().select_related('match', 'team', 'player')
    serializer_class = MatchEventSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['match', 'label', 'source', 'team', 'player']
    ordering_fields = ['t_sec', 'created_at']
    ordering = ['t_sec']


# Add this import at the top
from django.utils import timezone
