"""
Match models
"""
from django.db import models
from django.utils import timezone
import uuid


class Match(models.Model):
    """Match model"""
    
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('uploaded', 'Uploaded'),
        ('processing', 'Processing'),
        ('ready', 'Ready'),
        ('failed', 'Failed'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    team = models.ForeignKey('teams.Team', on_delete=models.CASCADE, related_name='matches')
    opponent_name = models.CharField(max_length=200)
    opponent_team = models.ForeignKey('teams.Team', on_delete=models.SET_NULL, null=True, blank=True, related_name='opponent_matches')
    
    home_score = models.IntegerField(null=True, blank=True)
    away_score = models.IntegerField(null=True, blank=True)
    is_home_team = models.BooleanField(default=True)
    
    date = models.DateField()
    location = models.CharField(max_length=300, blank=True, null=True)
    zone = models.CharField(max_length=100, blank=True, null=True)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    verified = models.BooleanField(default=False)
    home_team_verified = models.BooleanField(default=False)
    away_team_verified = models.BooleanField(default=False)
    
    stitched_asset = models.ForeignKey('videos.VideoAsset', on_delete=models.SET_NULL, null=True, blank=True, related_name='match_stitched')
    
    started_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    created_by = models.ForeignKey('users.User', on_delete=models.SET_NULL, null=True, related_name='created_matches')
    organizer = models.ForeignKey('users.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='organized_matches', help_text='Host/organizer who arranged this match')
    
    class Meta:
        db_table = 'matches'
        verbose_name = 'Match'
        verbose_name_plural = 'Matches'
        ordering = ['-date', '-created_at']
    
    def __str__(self):
        return f"{self.team.name} vs {self.opponent_name} - {self.date}"


class MatchEvent(models.Model):
    """Match events (goals, fouls, etc.)"""
    
    EVENT_LABELS = [
        ('goal', 'Goal'),
        ('shot_on_target', 'Shot on Target'),
        ('shot_off_target', 'Shot off Target'),
        ('foul', 'Foul'),
        ('substitution', 'Substitution'),
        ('ball_out', 'Ball Out'),
        ('mistake_conceded', 'Mistake Conceded'),
        ('corner', 'Corner'),
        ('free_kick', 'Free Kick'),
        ('penalty', 'Penalty'),
    ]
    
    EVENT_SOURCES = [
        ('manual', 'Manual'),
        ('ai', 'AI'),
        ('wearable', 'Wearable'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    match = models.ForeignKey('Match', on_delete=models.CASCADE, related_name='events')
    t_sec = models.FloatField(help_text='Timestamp in seconds')
    label = models.CharField(max_length=50, choices=EVENT_LABELS)
    team = models.ForeignKey('teams.Team', on_delete=models.SET_NULL, null=True, blank=True, related_name='events')
    player = models.ForeignKey('players.Player', on_delete=models.SET_NULL, null=True, blank=True, related_name='events')
    source = models.CharField(max_length=20, choices=EVENT_SOURCES)
    confidence = models.FloatField(null=True, blank=True, help_text='AI confidence score')
    meta = models.JSONField(default=dict, blank=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        db_table = 'match_events'
        verbose_name = 'Match Event'
        verbose_name_plural = 'Match Events'
        ordering = ['match', 't_sec']
    
    def __str__(self):
        return f"{self.match} - {self.label} @ {self.t_sec}s"


class MatchAcknowledgment(models.Model):
    """Match acknowledgments from teams and players"""
    
    ENTITY_TYPES = [
        ('team', 'Team'),
        ('player', 'Player'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    match = models.ForeignKey('Match', on_delete=models.CASCADE, related_name='acknowledgments')
    entity_type = models.CharField(max_length=10, choices=ENTITY_TYPES)
    entity_id = models.UUIDField()  # Generic relation
    acknowledged = models.BooleanField(default=False)
    acknowledged_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        db_table = 'match_acknowledgments'
        verbose_name = 'Match Acknowledgment'
        verbose_name_plural = 'Match Acknowledgments'
        unique_together = ['match', 'entity_type', 'entity_id']
    
    def __str__(self):
        return f"{self.entity_type} acknowledgment for {self.match}"


class MatchAward(models.Model):
    """Match awards for outstanding player performances"""
    
    AWARD_TYPES = [
        ('man_of_the_match', 'Man of the Match'),
        ('most_passes', 'Most Complete Passes'),
        ('most_dribbles', 'Most Dribbles'),
        ('most_tackles', 'Most Tackles/Stopper'),
        ('most_active', 'Most Active Player'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    match = models.ForeignKey('Match', on_delete=models.CASCADE, related_name='awards')
    award_type = models.CharField(max_length=50, choices=AWARD_TYPES)
    player = models.ForeignKey('players.Player', on_delete=models.CASCADE, related_name='awards')
    
    # Stats that support the award
    stat_value = models.FloatField(null=True, blank=True, help_text='Supporting stat value (e.g., number of passes)')
    description = models.TextField(blank=True, help_text='Award description/justification')
    
    # Who assigned the award
    assigned_by = models.ForeignKey('users.User', on_delete=models.SET_NULL, null=True, related_name='assigned_awards')
    is_ai_generated = models.BooleanField(default=False, help_text='Was this award AI-generated?')
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'match_awards'
        verbose_name = 'Match Award'
        verbose_name_plural = 'Match Awards'
        ordering = ['-created_at']
        unique_together = ['match', 'award_type']  # One award of each type per match
    
    def __str__(self):
        return f"{self.player.name} - {self.get_award_type_display()} ({self.match})"

