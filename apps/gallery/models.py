"""
Gallery and content models
"""
from django.db import models
from django.utils import timezone
from datetime import timedelta
import uuid


class GalleryItem(models.Model):
    """Gallery items (highlights, reels, photos)"""
    
    TYPE_CHOICES = [
        ('clip', 'Clip'),
        ('reel', 'Reel'),
        ('photo', 'Photo'),
    ]
    
    SUBJECT_CHOICES = [
        ('team', 'Team'),
        ('player', 'Player'),
    ]
    
    CATEGORY_CHOICES = [
        ('overall', 'Overall'),
        ('good', 'Good'),
        ('bad', 'Bad'),
        ('ai', 'AI Enhanced'),
    ]
    
    AI_ENHANCEMENT_CHOICES = [
        ('slowmo', 'Slow Motion'),
        ('spotlight', 'Spotlight'),
        ('replay', 'Replay'),
        ('social', 'Social Optimized'),
        ('best_frame', 'Best Frame'),
        ('upscale', 'Upscaled'),
        ('bg_remove', 'Background Removed'),
        ('template', 'Template Applied'),
        ('crop', 'Cropped'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    match = models.ForeignKey('matches.Match', on_delete=models.CASCADE, related_name='gallery_items')
    object_key = models.CharField(max_length=500, help_text='Storage key')
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    subject = models.CharField(max_length=20, choices=SUBJECT_CHOICES)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    
    player = models.ForeignKey('players.Player', on_delete=models.SET_NULL, null=True, blank=True, related_name='gallery_items')
    
    thumbnail_url = models.CharField(max_length=500)
    url = models.CharField(max_length=500, blank=True, null=True, help_text='Signed URL')
    
    expires_at = models.DateTimeField(help_text='Expiry date for gallery item')
    share_score = models.IntegerField(default=0, help_text='0-100 share quality score')
    
    # Media properties
    duration = models.FloatField(null=True, blank=True, help_text='Duration for videos')
    width = models.IntegerField(null=True, blank=True, help_text='Width for photos')
    height = models.IntegerField(null=True, blank=True, help_text='Height for photos')
    
    ai_enhancement = models.CharField(max_length=20, choices=AI_ENHANCEMENT_CHOICES, blank=True, null=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        db_table = 'gallery_items'
        verbose_name = 'Gallery Item'
        verbose_name_plural = 'Gallery Items'
        ordering = ['-share_score', '-created_at']
    
    def __str__(self):
        return f"{self.type} - {self.category} for {self.match}"
    
    def is_expired(self):
        return timezone.now() > self.expires_at
    
    def save(self, *args, **kwargs):
        # Set expiry date if not set
        if not self.expires_at:
            from django.conf import settings
            expiry_days = getattr(settings, 'GALLERY_EXPIRY_DAYS', 7)
            self.expires_at = timezone.now() + timedelta(days=expiry_days)
        super().save(*args, **kwargs)


class Highlight(models.Model):
    """Highlight clips"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    match = models.ForeignKey('matches.Match', on_delete=models.CASCADE, related_name='highlights')
    event = models.ForeignKey('matches.MatchEvent', on_delete=models.SET_NULL, null=True, blank=True, related_name='highlights')
    player = models.ForeignKey('players.Player', on_delete=models.SET_NULL, null=True, blank=True, related_name='highlights')
    
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    
    s3_key = models.CharField(max_length=500)
    hls_url = models.CharField(max_length=500, blank=True, null=True)
    thumbnail_url = models.CharField(max_length=500, blank=True, null=True)
    
    duration = models.FloatField(help_text='Duration in seconds')
    start_time = models.FloatField(help_text='Start time in match')
    end_time = models.FloatField(help_text='End time in match')
    
    share_token = models.CharField(max_length=100, unique=True, blank=True, null=True)
    view_count = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        db_table = 'highlights'
        verbose_name = 'Highlight'
        verbose_name_plural = 'Highlights'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.match}"


class Photo(models.Model):
    """Photo captures"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    match = models.ForeignKey('matches.Match', on_delete=models.CASCADE, related_name='photos')
    event = models.ForeignKey('matches.MatchEvent', on_delete=models.SET_NULL, null=True, blank=True, related_name='photos')
    player = models.ForeignKey('players.Player', on_delete=models.SET_NULL, null=True, blank=True, related_name='photos')
    
    s3_key = models.CharField(max_length=500)
    url = models.CharField(max_length=500)
    thumbnail_url = models.CharField(max_length=500, blank=True, null=True)
    
    width = models.IntegerField()
    height = models.IntegerField()
    crop_ratio = models.CharField(max_length=20, blank=True, null=True, help_text='e.g., 16:9, 1:1, 9:16')
    
    ai_enhancement = models.CharField(max_length=20, blank=True, null=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        db_table = 'photos'
        verbose_name = 'Photo'
        verbose_name_plural = 'Photos'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Photo from {self.match}"


class ContentGenerationJob(models.Model):
    """Async content generation job tracking"""
    
    JOB_TYPES = [
        ('highlights', 'Generate Highlights'),
        ('reels', 'Generate Reels'),
        ('photos', 'Generate Photos'),
        ('all', 'Generate All Content'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    match = models.ForeignKey('matches.Match', on_delete=models.CASCADE, related_name='content_jobs')
    job_type = models.CharField(max_length=20, choices=JOB_TYPES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    progress = models.IntegerField(default=0, help_text='0-100')
    
    result = models.JSONField(default=dict, blank=True)
    error = models.TextField(blank=True, null=True)
    
    celery_task_id = models.CharField(max_length=100, blank=True, null=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'content_generation_jobs'
        verbose_name = 'Content Generation Job'
        verbose_name_plural = 'Content Generation Jobs'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.job_type} job for {self.match} - {self.status}"
