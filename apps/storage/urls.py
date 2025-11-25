"""
Storage app URL configuration
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import StorageViewSet

router = DefaultRouter()
router.register(r'storage', StorageViewSet, basename='storage')

urlpatterns = [
    path('', include(router.urls)),
]





