"""
Gallery views
"""
from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from django.conf import settings
import secrets
from .models import GalleryItem, Highlight, Photo, ContentGenerationJob
from .serializers import (
    GalleryItemSerializer, HighlightSerializer, HighlightCreateSerializer,
    PhotoSerializer, ContentGenerationJobSerializer, ContentGenerationRequestSerializer
)
from config.exceptions import success_response


class GalleryItemViewSet(viewsets.ModelViewSet):
    """Gallery item viewset"""
    
    queryset = GalleryItem.objects.filter(expires_at__gt=timezone.now()).select_related('match', 'player')
    serializer_class = GalleryItemSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['match', 'type', 'subject', 'category', 'player']
    ordering_fields = ['share_score', 'created_at']
    ordering = ['-share_score', '-created_at']
    
    @action(detail=True, methods=['get'])
    def signed_url(self, request, pk=None):
        """Get signed URL for gallery item"""
        item = self.get_object()
        
        # TODO: Generate actual signed URL from storage service
        # For now, return the object key with expiry info
        expiry_hours = settings.SIGNED_URL_EXPIRY_HOURS
        
        return Response(success_response({
            'url': item.object_key,  # Will be replaced with signed URL
            'ttlSec': expiry_hours * 3600,
            'expiresAt': item.expires_at
        }))


class HighlightViewSet(viewsets.ModelViewSet):
    """Highlight viewset"""
    
    queryset = Highlight.objects.all().select_related('match', 'player', 'event')
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['match', 'player']
    search_fields = ['title', 'description']
    ordering_fields = ['created_at', 'view_count']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return HighlightCreateSerializer
        return HighlightSerializer
    
    def perform_create(self, serializer):
        """Create highlight with unique share token"""
        share_token = secrets.token_urlsafe(16)
        serializer.save(share_token=share_token)
    
    @action(detail=True, methods=['post'])
    def share(self, request, pk=None):
        """Generate share link for highlight"""
        highlight = self.get_object()
        
        if not highlight.share_token:
            highlight.share_token = secrets.token_urlsafe(16)
            highlight.save()
        
        share_url = f"{request.build_absolute_uri('/')[:-1]}/api/highlights/public/{highlight.share_token}"
        
        return Response(success_response({
            'shareToken': highlight.share_token,
            'shareUrl': share_url,
            'expiresAt': None  # Highlights don't expire by default
        }))
    
    @action(detail=False, methods=['get'], url_path='public/(?P<share_token>[^/.]+)', permission_classes=[AllowAny])
    def public(self, request, share_token=None):
        """Get public highlight by share token"""
        try:
            highlight = Highlight.objects.get(share_token=share_token)
            highlight.view_count += 1
            highlight.save(update_fields=['view_count'])
            
            serializer = self.get_serializer(highlight)
            return Response(success_response(serializer.data))
        except Highlight.DoesNotExist:
            return Response(
                {'success': False, 'message': 'Highlight not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class PhotoViewSet(viewsets.ModelViewSet):
    """Photo viewset"""
    
    queryset = Photo.objects.all().select_related('match', 'player', 'event')
    serializer_class = PhotoSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['match', 'player', 'ai_enhancement']
    ordering = ['-created_at']


class ContentGenerationJobViewSet(viewsets.ReadOnlyModelViewSet):
    """Content generation job viewset (read-only)"""
    
    queryset = ContentGenerationJob.objects.all().select_related('match')
    serializer_class = ContentGenerationJobSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['match', 'job_type', 'status']
    ordering = ['-created_at']


class ContentGenerationView(viewsets.ViewSet):
    """Content generation viewset"""
    
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['post'])
    def generate(self, request):
        """Generate content for a match"""
        serializer = ContentGenerationRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        match_id = request.data.get('match_id')
        if not match_id:
            return Response(
                {'success': False, 'message': 'match_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        from apps.matches.models import Match
        try:
            match = Match.objects.get(id=match_id)
        except Match.DoesNotExist:
            return Response(
                {'success': False, 'message': 'Match not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Create content generation job
        job = ContentGenerationJob.objects.create(
            match=match,
            job_type='all' if 'all' in serializer.validated_data['types'] else serializer.validated_data['types'][0],
            status='pending'
        )
        
        # TODO: Trigger Celery task
        
        return Response(success_response({
            'jobId': str(job.id),
            'estimatedTime': 300,  # 5 minutes estimate
            'status': job.status
        }), status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['get'], url_path='job/(?P<job_id>[^/.]+)')
    def job_status(self, request, job_id=None):
        """Get content generation job status"""
        try:
            job = ContentGenerationJob.objects.get(id=job_id)
            serializer = ContentGenerationJobSerializer(job)
            return Response(success_response(serializer.data))
        except ContentGenerationJob.DoesNotExist:
            return Response(
                {'success': False, 'message': 'Job not found'},
                status=status.HTTP_404_NOT_FOUND
            )
