"""
Statistics models for player performance tracking
"""
from django.db import models
from django.utils import timezone
import uuid
from apps.players.models import Player
from apps.matches.models import Match


class PlayerMatchStats(models.Model):
    """Statistics for a player in a specific match"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    player = models.ForeignKey(
        Player,
        on_delete=models.CASCADE,
        related_name='match_statistics'
    )
    match = models.ForeignKey(
        Match,
        on_delete=models.CASCADE,
        related_name='match_statistics'
    )
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Performance Metrics
    goals = models.IntegerField(default=0, help_text="Goals scored")
    assists = models.IntegerField(default=0, help_text="Assists made")
    shots = models.IntegerField(default=0, help_text="Total shots")
    shots_on_target = models.IntegerField(default=0, help_text="Shots on target")
    
    # Physical Metrics
    distance_covered = models.FloatField(
        default=0.0,
        help_text="Distance covered in km"
    )
    sprints = models.IntegerField(default=0, help_text="Number of sprints")
    max_speed = models.FloatField(
        default=0.0,
        help_text="Maximum speed in km/h"
    )
    
    # Defensive Metrics
    tackles = models.IntegerField(default=0, help_text="Tackles made")
    interceptions = models.IntegerField(default=0, help_text="Interceptions")
    clearances = models.IntegerField(default=0, help_text="Clearances")
    
    # Discipline
    yellow_cards = models.IntegerField(default=0, help_text="Yellow cards received")
    red_cards = models.IntegerField(default=0, help_text="Red cards received")
    fouls_committed = models.IntegerField(default=0, help_text="Fouls committed")
    
    # Time
    minutes_played = models.IntegerField(default=0, help_text="Minutes played")
    
    # Rating
    rating = models.FloatField(
        null=True,
        blank=True,
        help_text="Performance rating (0-10)"
    )
    
    class Meta:
        verbose_name = "Player Match Statistics"
        verbose_name_plural = "Player Match Statistics"
        unique_together = ['player', 'match']
        ordering = ['-match__date', '-created_at']
    
    def __str__(self):
        return f"{self.player.full_name} - {self.match.opponent_name} ({self.match.date})"
    
    @property
    def shot_accuracy(self):
        """Calculate shot accuracy percentage"""
        if self.shots == 0:
            return 0
        return round((self.shots_on_target / self.shots) * 100, 1)

