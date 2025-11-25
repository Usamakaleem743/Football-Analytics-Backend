#!/usr/bin/env python
"""
Quick script to check database status
Run: python check_db.py
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.users.models import User
from apps.teams.models import Team
from apps.players.models import Player
from apps.matches.models import Match
from apps.stats.models import PlayerMatchStats
from apps.highlights.models import Highlight

print("\n" + "=" * 60)
print(" " * 20 + "DATABASE STATUS")
print("=" * 60)

# Check Users
users = User.objects.all()
print(f"\n👥 USERS: {users.count()}")
if users.exists():
    for u in users:
        print(f"   ✓ {u.email} | {u.first_name} {u.last_name}")
        print(f"     ID: {u.id}")
else:
    print("   ⚠️  No users found - create an account at /signup")

# Check Teams
teams = Team.objects.all()
print(f"\n🏆 TEAMS: {teams.count()}")
if teams.exists():
    for t in teams:
        player_count = Player.objects.filter(team=t).count()
        print(f"   ✓ {t.name} ({t.league})")
        print(f"     ID: {t.id} | Players: {player_count}")
else:
    print("   ⚠️  No teams found - create one at /my-profile")

# Check Players
players = Player.objects.all()
print(f"\n⚽ PLAYERS: {players.count()}")
if players.exists():
    for p in players:
        user_status = "✓ LINKED" if p.user else "✗ NOT LINKED"
        team_name = p.team.name if p.team else "No Team"
        print(f"   • {p.full_name} (#{p.jersey_number or '?'}) - {p.position or 'No Position'}")
        print(f"     ID: {p.id}")
        print(f"     User: {user_status}")
        print(f"     Team: {team_name}")
else:
    print("   ⚠️  No players found - join a team at /my-profile")

# Check Matches
matches = Match.objects.all()
print(f"\n🏟️  MATCHES: {matches.count()}")
if matches.exists():
    for m in matches[:5]:  # Show first 5
        print(f"   ✓ vs {m.opponent_name} on {m.date}")
        print(f"     ID: {m.id} | Status: {m.status}")
    if matches.count() > 5:
        print(f"   ... and {matches.count() - 5} more")
else:
    print("   ⚠️  No matches found - create one at /match/new")

# Check Stats
stats = PlayerMatchStats.objects.all()
print(f"\n📊 PLAYER STATS: {stats.count()}")
if stats.exists():
    for s in stats[:3]:  # Show first 3
        print(f"   ✓ {s.player.full_name}: {s.goals}G {s.assists}A | Rating: {s.rating or 'N/A'}")
else:
    print("   ⚠️  No stats found - add via Django admin")

# Check Highlights
highlights = Highlight.objects.all()
print(f"\n🎬 HIGHLIGHTS: {highlights.count()}")
if highlights.exists():
    for h in highlights[:3]:  # Show first 3
        print(f"   ✓ {h.title} ({h.type}) at {h.formatted_timestamp}")
else:
    print("   ⚠️  No highlights found - add via Django admin")

print("\n" + "=" * 60)

# Summary
print("\n📋 SUMMARY:")
issues = []

if users.count() == 0:
    issues.append("❌ No users - register at /signup")
    
if teams.count() == 0:
    issues.append("❌ No teams - create at /my-profile")
    
if players.count() == 0:
    issues.append("❌ No players - join team at /my-profile")
elif players.filter(user__isnull=True).exists():
    unlinked = players.filter(user__isnull=True).count()
    issues.append(f"⚠️  {unlinked} player(s) not linked to user")

if matches.count() == 0:
    issues.append("❌ No matches - create at /match/new")

if stats.count() == 0:
    issues.append("⚠️  No stats - add via Django admin")

if issues:
    for issue in issues:
        print(f"  {issue}")
else:
    print("  ✅ Everything looks good!")

print("\n" + "=" * 60 + "\n")






