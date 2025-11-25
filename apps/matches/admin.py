from django.contrib import admin
from .models import Match, MatchEvent, MatchAcknowledgment


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ('team', 'opponent_name', 'date', 'status', 'verified', 'created_at')
    list_filter = ('status', 'verified', 'date')
    search_fields = ('team__name', 'opponent_name', 'location')
    readonly_fields = ('id', 'created_at', 'updated_at')


@admin.register(MatchEvent)
class MatchEventAdmin(admin.ModelAdmin):
    list_display = ('match', 'label', 't_sec', 'player', 'source', 'confidence')
    list_filter = ('label', 'source', 'match')
    search_fields = ('match__team__name', 'player__first_name', 'player__last_name')
    readonly_fields = ('id', 'created_at')


@admin.register(MatchAcknowledgment)
class MatchAcknowledgmentAdmin(admin.ModelAdmin):
    list_display = ('match', 'entity_type', 'acknowledged', 'acknowledged_at')
    list_filter = ('entity_type', 'acknowledged')
    readonly_fields = ('id', 'created_at')
