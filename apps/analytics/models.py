"""
Analytics models
"""
from django.db import models
from django.utils import timezone
import uuid


class PlayerStats(models.Model):
    """Player statistics for a match"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    player = models.ForeignKey('players.Player', on_delete=models.CASCADE, related_name='stats')
    match = models.ForeignKey('matches.Match', on_delete=models.CASCADE, related_name='player_stats')
    
    minutes_played = models.FloatField(default=0)
    involvement_count = models.IntegerField(default=0, help_text='Touches, passes, etc.')
    heatmap_url = models.CharField(max_length=500, blank=True, null=True)
    distance_covered = models.FloatField(null=True, blank=True, help_text='Distance in km')
    sprints = models.IntegerField(null=True, blank=True)
    top_speed = models.FloatField(null=True, blank=True, help_text='Speed in km/h')
    
    # Additional stats
    goals = models.IntegerField(default=0)
    assists = models.IntegerField(default=0)
    shots = models.IntegerField(default=0)
    shots_on_target = models.IntegerField(default=0)
    passes = models.IntegerField(default=0)
    pass_accuracy = models.FloatField(null=True, blank=True, help_text='Percentage')
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'player_stats'
        verbose_name = 'Player Statistics'
        verbose_name_plural = 'Player Statistics'
        unique_together = ['player', 'match']
    
    def __str__(self):
        return f"{self.player.full_name} stats for {self.match}"


class TeamStats(models.Model):
    """Team statistics for a match"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    team = models.ForeignKey('teams.Team', on_delete=models.CASCADE, related_name='stats')
    match = models.ForeignKey('matches.Match', on_delete=models.CASCADE, related_name='team_stats')
    
    heatmap_url = models.CharField(max_length=500, blank=True, null=True)
    shot_map_url = models.CharField(max_length=500, blank=True, null=True)
    final_third_entries = models.IntegerField(null=True, blank=True)
    possession_proxy = models.FloatField(null=True, blank=True, help_text='0-100')
    total_passes = models.IntegerField(null=True, blank=True)
    pass_accuracy = models.FloatField(null=True, blank=True, help_text='Percentage')
    
    # Additional stats
    shots = models.IntegerField(default=0)
    shots_on_target = models.IntegerField(default=0)
    corners = models.IntegerField(default=0)
    fouls = models.IntegerField(default=0)
    offsides = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'team_stats'
        verbose_name = 'Team Statistics'
        verbose_name_plural = 'Team Statistics'
        unique_together = ['team', 'match']
    
    def __str__(self):
        return f"{self.team.name} stats for {self.match}"
