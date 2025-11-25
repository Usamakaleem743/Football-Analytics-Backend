"""
Team models
"""
from django.db import models
from django.utils import timezone
import uuid


class Team(models.Model):
    """Team model"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    logo = models.CharField(max_length=500, blank=True, null=True)
    league = models.CharField(max_length=200, blank=True, null=True)
    created_by = models.ForeignKey('users.User', on_delete=models.SET_NULL, null=True, related_name='created_teams')
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'teams'
        verbose_name = 'Team'
        verbose_name_plural = 'Teams'
        ordering = ['name']
    
    def __str__(self):
        return self.name
