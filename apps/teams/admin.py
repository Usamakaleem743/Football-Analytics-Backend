from django.contrib import admin
from .models import Team


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ('name', 'league', 'created_by', 'created_at')
    list_filter = ('league', 'created_at')
    search_fields = ('name', 'league')
    readonly_fields = ('id', 'created_at', 'updated_at')
