from django.contrib import admin
from .models import PlayerStats, TeamStats


@admin.register(PlayerStats)
class PlayerStatsAdmin(admin.ModelAdmin):
    list_display = ('player', 'match', 'minutes_played', 'involvement_count', 'goals', 'assists')
    list_filter = ('match', 'player')
    search_fields = ('player__first_name', 'player__last_name', 'match__team__name')
    readonly_fields = ('id', 'created_at', 'updated_at')


@admin.register(TeamStats)
class TeamStatsAdmin(admin.ModelAdmin):
    list_display = ('team', 'match', 'possession_proxy', 'shots', 'shots_on_target')
    list_filter = ('match', 'team')
    search_fields = ('team__name', 'match__team__name')
    readonly_fields = ('id', 'created_at', 'updated_at')
