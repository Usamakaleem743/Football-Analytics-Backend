"""
Player models
"""
from django.db import models
from django.utils import timezone
import uuid


class Player(models.Model):
    """Player model"""
    
    POSITION_CHOICES = [
        ('Goalkeeper', 'Goalkeeper'),
        ('Defender', 'Defender'),
        ('Midfielder', 'Midfielder'),
        ('Forward', 'Forward'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        'users.User',
        on_delete=models.CASCADE,
        related_name='player_profile',
        null=True,
        blank=True,
        help_text="User account linked to this player"
    )
    team = models.ForeignKey('teams.Team', on_delete=models.SET_NULL, null=True, blank=True, related_name='players')
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    jersey_number = models.IntegerField(null=True, blank=True)
    position = models.CharField(max_length=50, choices=POSITION_CHOICES, blank=True, null=True)
    avatar = models.CharField(max_length=500, blank=True, null=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'players'
        verbose_name = 'Player'
        verbose_name_plural = 'Players'
        ordering = ['team', 'jersey_number']
    
    def __str__(self):
        if self.jersey_number:
            return f"#{self.jersey_number} {self.first_name} {self.last_name}"
        return f"{self.first_name} {self.last_name}"
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"


class PlayerParticipation(models.Model):
    """Tracks player participation in matches"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    match = models.ForeignKey('matches.Match', on_delete=models.CASCADE, related_name='player_participations')
    player = models.ForeignKey('Player', on_delete=models.CASCADE, related_name='participations')
    team = models.ForeignKey('teams.Team', on_delete=models.CASCADE, related_name='player_participations')
    jersey_number = models.IntegerField()
    acknowledged = models.BooleanField(default=False)
    acknowledged_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        db_table = 'player_participations'
        verbose_name = 'Player Participation'
        verbose_name_plural = 'Player Participations'
        unique_together = ['match', 'player']
    
    def __str__(self):
        return f"{self.player.full_name} in Match {self.match.id}"
