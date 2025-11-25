"""
Highlight models for match video clips
"""
from django.db import models
from django.utils import timezone
import uuid
from apps.matches.models import Match
from apps.players.models import Player


class Highlight(models.Model):
    """A highlight clip from a match"""
    
    HIGHLIGHT_TYPES = [
        ('goal', 'Goal'),
        ('save', 'Save'),
        ('assist', 'Assist'),
        ('corner', 'Corner Kick'),
        ('freekick', 'Free Kick'),
        ('penalty', 'Penalty'),
        ('card', 'Card (Yellow/Red)'),
        ('skill', 'Skill Move'),
        ('tackle', 'Tackle'),
        ('other', 'Other'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    match = models.ForeignKey(
        Match,
        on_delete=models.CASCADE,
        related_name='match_highlights'
    )
    title = models.CharField(
        max_length=200,
        help_text="Title of the highlight (e.g., 'Goal - 23\'')"
    )
    type = models.CharField(
        max_length=20,
        choices=HIGHLIGHT_TYPES,
        default='other'
    )
    description = models.TextField(blank=True, help_text="Optional description")
    
    # Timestamp in video
    timestamp_start = models.IntegerField(
        help_text="Start time in seconds from video start"
    )
    timestamp_end = models.IntegerField(
        help_text="End time in seconds from video start"
    )
    
    # Video reference
    video_url = models.URLField(
        blank=True,
        help_text="Direct URL to highlight clip (if generated)"
    )
    thumbnail = models.URLField(
        blank=True,
        help_text="Thumbnail image URL"
    )
    
    # Players involved
    players = models.ManyToManyField(
        Player,
        blank=True,
        related_name='match_highlights',
        help_text="Players featured in this highlight"
    )
    
    # Monetization (for future)
    is_free = models.BooleanField(
        default=True,
        help_text="Whether this highlight is free to view"
    )
    price = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0.00,
        help_text="Price in currency"
    )
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Highlight"
        verbose_name_plural = "Highlights"
        ordering = ['match', 'timestamp_start']
    
    def __str__(self):
        return f"{self.title} - {self.match.opponent_name}"
    
    @property
    def duration(self):
        """Get duration of highlight in seconds"""
        return self.timestamp_end - self.timestamp_start
    
    @property
    def formatted_timestamp(self):
        """Get formatted timestamp (e.g., '23:15')"""
        minutes = self.timestamp_start // 60
        seconds = self.timestamp_start % 60
        return f"{minutes}:{seconds:02d}"

