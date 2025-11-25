from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import PlayerMatchStatsViewSet

router = DefaultRouter()
router.register(r'stats', PlayerMatchStatsViewSet, basename='playermatchstats')

urlpatterns = [
    path('', include(router.urls)),
]






