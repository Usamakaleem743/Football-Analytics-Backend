"""
Main URL configuration
"""
from django.contrib import admin
from django.urls import path, include
from rest_framework import routers
from rest_framework_simplejwt.views import TokenRefreshView

# Import viewsets
from apps.users.views import UserViewSet, AuthViewSet
from apps.teams.views import TeamViewSet
from apps.players.views import PlayerViewSet, PlayerParticipationViewSet
from apps.matches.views import MatchViewSet, MatchEventViewSet
from apps.videos.views import VideoAssetViewSet, TrackViewSet, RosterMapViewSet, WearablesViewSet
from apps.analytics.views import PlayerStatsViewSet, TeamStatsViewSet, FeatureFlagsView
from apps.gallery.views import GalleryItemViewSet, HighlightViewSet as GalleryHighlightViewSet, PhotoViewSet, ContentGenerationJobViewSet, ContentGenerationView
from apps.storage.views import StorageViewSet
from apps.stats.views import PlayerMatchStatsViewSet
from apps.highlights.views import HighlightViewSet as MatchHighlightViewSet

# Create router
router = routers.DefaultRouter()

# Register viewsets
router.register(r'users', UserViewSet, basename='user')
router.register(r'teams', TeamViewSet, basename='team')
router.register(r'players', PlayerViewSet, basename='player')
router.register(r'player-participations', PlayerParticipationViewSet, basename='player-participation')
router.register(r'matches', MatchViewSet, basename='match')
router.register(r'match-events', MatchEventViewSet, basename='match-event')
router.register(r'videos', VideoAssetViewSet, basename='video')
router.register(r'tracks', TrackViewSet, basename='track')
router.register(r'roster-maps', RosterMapViewSet, basename='roster-map')
router.register(r'wearables', WearablesViewSet, basename='wearables')
router.register(r'player-stats', PlayerStatsViewSet, basename='player-stats')
router.register(r'team-stats', TeamStatsViewSet, basename='team-stats')
router.register(r'gallery', GalleryItemViewSet, basename='gallery')
router.register(r'highlights', GalleryHighlightViewSet, basename='highlight')
router.register(r'photos', PhotoViewSet, basename='photo')
router.register(r'match-stats', PlayerMatchStatsViewSet, basename='match-stats')
router.register(r'match-highlights', MatchHighlightViewSet, basename='match-highlight')
router.register(r'content-jobs', ContentGenerationJobViewSet, basename='content-job')
# Custom viewsets without standard CRUD
router.register(r'auth', AuthViewSet, basename='auth')
router.register(r'features', FeatureFlagsView, basename='features')
router.register(r'content', ContentGenerationView, basename='content')
router.register(r'storage', StorageViewSet, basename='storage')

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),
    
    # API
    path('api/', include(router.urls)),
    
    # JWT Token endpoints
    path('api/auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # Health check
    path('health/', lambda request: __import__('django.http').JsonResponse({'status': 'ok'})),
]

# Customize admin site
admin.site.site_header = 'Football Analytics Administration'
admin.site.site_title = 'Football Analytics Admin'
admin.site.index_title = 'Welcome to Football Analytics Platform'
