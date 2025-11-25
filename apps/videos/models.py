"""
Video and tracking models
"""
from django.db import models
from django.utils import timezone
import uuid


class VideoAsset(models.Model):
    """Video asset model"""
    
    TYPE_CHOICES = [
        ('raw', 'Raw'),
        ('stitched', 'Stitched'),
        ('clip', 'Clip'),
        ('reel', 'Reel'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    match = models.ForeignKey('matches.Match', on_delete=models.CASCADE, related_name='video_assets')
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    angle = models.IntegerField(null=True, blank=True, help_text='Camera angle for raw videos')
    
    s3_key = models.CharField(max_length=500)
    hls_url = models.CharField(max_length=500, blank=True, null=True)
    duration = models.FloatField(null=True, blank=True, help_text='Duration in seconds')
    offset = models.FloatField(null=True, blank=True, help_text='Sync offset in seconds')
    
    meta = models.JSONField(default=dict, blank=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        db_table = 'video_assets'
        verbose_name = 'Video Asset'
        verbose_name_plural = 'Video Assets'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.type} video for {self.match}"


class Track(models.Model):
    """Player tracking data"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    match = models.ForeignKey('matches.Match', on_delete=models.CASCADE, related_name='tracks')
    track_id = models.CharField(max_length=100, help_text='Unique track identifier')
    
    meta = models.JSONField(default=dict, help_text='Tracking metadata (frames, confidence, etc.)')
    
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        db_table = 'tracks'
        verbose_name = 'Track'
        verbose_name_plural = 'Tracks'
        unique_together = ['match', 'track_id']
    
    def __str__(self):
        return f"Track {self.track_id} for {self.match}"


class RosterMap(models.Model):
    """Maps jersey numbers to tracks and players"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    match = models.ForeignKey('matches.Match', on_delete=models.CASCADE, related_name='roster_maps')
    jersey_number = models.IntegerField()
    track = models.ForeignKey('Track', on_delete=models.CASCADE, related_name='roster_maps')
    player = models.ForeignKey('players.Player', on_delete=models.SET_NULL, null=True, blank=True, related_name='roster_maps')
    confidence = models.FloatField(null=True, blank=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        db_table = 'roster_maps'
        verbose_name = 'Roster Map'
        verbose_name_plural = 'Roster Maps'
        unique_together = ['match', 'jersey_number', 'track']
    
    def __str__(self):
        return f"#{self.jersey_number} -> Track {self.track.track_id}"


class Wearables(models.Model):
    """Wearables data upload"""
    
    STATUS_CHOICES = [
        ('uploading', 'Uploading'),
        ('uploaded', 'Uploaded'),
        ('validated', 'Validated'),
        ('failed', 'Failed'),
    ]
    
    FORMAT_CHOICES = [
        ('json', 'JSON'),
        ('csv', 'CSV'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    match = models.ForeignKey('matches.Match', on_delete=models.CASCADE, related_name='wearables')
    file_name = models.CharField(max_length=255)
    file_size = models.BigIntegerField()
    data_format = models.CharField(max_length=10, choices=FORMAT_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='uploading')
    
    s3_key = models.CharField(max_length=500)
    data = models.JSONField(default=dict, blank=True, help_text='Parsed wearables data')
    
    uploaded_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        db_table = 'wearables'
        verbose_name = 'Wearables'
        verbose_name_plural = 'Wearables'
    
    def __str__(self):
        return f"Wearables for {self.match} - {self.file_name}"
