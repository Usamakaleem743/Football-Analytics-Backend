from django.contrib import admin
from .models import PlayerMatchStats


@admin.register(PlayerMatchStats)
class PlayerMatchStatsAdmin(admin.ModelAdmin):
    list_display = [
        'player',
        'match',
        'goals',
        'assists',
        'minutes_played',
        'rating',
        'created_at'
    ]
    list_filter = ['match__date', 'player']
    search_fields = ['player__first_name', 'player__last_name', 'match__opponent_name']
    readonly_fields = ['created_at', 'updated_at', 'shot_accuracy']
    
    fieldsets = (
        ('Match Information', {
            'fields': ('player', 'match', 'minutes_played', 'rating')
        }),
        ('Performance Metrics', {
            'fields': ('goals', 'assists', 'shots', 'shots_on_target', 'shot_accuracy')
        }),
        ('Physical Metrics', {
            'fields': ('distance_covered', 'sprints', 'max_speed')
        }),
        ('Defensive Metrics', {
            'fields': ('tackles', 'interceptions', 'clearances')
        }),
        ('Discipline', {
            'fields': ('yellow_cards', 'red_cards', 'fouls_committed')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )






