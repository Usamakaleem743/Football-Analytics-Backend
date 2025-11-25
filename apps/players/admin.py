from django.contrib import admin
from .models import Player, PlayerParticipation


@admin.register(Player)
class PlayerAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'jersey_number', 'position', 'team', 'created_at')
    list_filter = ('position', 'team', 'created_at')
    search_fields = ('first_name', 'last_name', 'jersey_number')
    readonly_fields = ('id', 'created_at', 'updated_at')


@admin.register(PlayerParticipation)
class PlayerParticipationAdmin(admin.ModelAdmin):
    list_display = ('player', 'match', 'team', 'jersey_number', 'acknowledged')
    list_filter = ('acknowledged', 'team')
    search_fields = ('player__first_name', 'player__last_name')
    readonly_fields = ('id', 'created_at')
