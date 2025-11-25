"""
Management command to seed the database with test data
"""
import random
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from apps.users.models import User
from apps.teams.models import Team
from apps.players.models import Player
from apps.matches.models import Match, MatchAward
from apps.analytics.models import PlayerStats, TeamStats


class Command(BaseCommand):
    help = 'Seed database with test data for development'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before seeding',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write('Clearing existing data...')
            Match.objects.all().delete()
            Player.objects.all().delete()
            Team.objects.all().delete()
            User.objects.filter(is_superuser=False).delete()
            self.stdout.write(self.style.SUCCESS('✅ Data cleared'))

        self.stdout.write('Starting database seeding...')

        # Create test users
        users = self.create_users()
        
        # Create teams
        teams = self.create_teams(users)
        
        # Create players
        players = self.create_players(users, teams)
        
        # Create matches
        matches = self.create_matches(teams)
        
        # Create match awards
        self.create_match_awards(matches, players)
        
        # Create player stats
        self.create_player_stats(matches, players)
        
        # Create team stats
        self.create_team_stats(matches, teams)

        self.stdout.write(self.style.SUCCESS('✅ Database seeded successfully!'))
        self.stdout.write(f'  - {len(users)} users')
        self.stdout.write(f'  - {len(teams)} teams')
        self.stdout.write(f'  - {len(players)} players')
        self.stdout.write(f'  - {len(matches)} matches')

    def create_users(self):
        """Create test users with different roles"""
        self.stdout.write('Creating users...')
        
        users = []
        
        # Coaches
        coach_data = [
            ('John', 'Smith', 'john.smith@football.com', 'coach'),
            ('Sarah', 'Johnson', 'sarah.johnson@football.com', 'coach'),
        ]
        
        # Players
        player_data = [
            ('Mike', 'Wilson', 'mike.wilson@football.com', 'player'),
            ('Alex', 'Brown', 'alex.brown@football.com', 'player'),
            ('Chris', 'Davis', 'chris.davis@football.com', 'player'),
            ('Jordan', 'Taylor', 'jordan.taylor@football.com', 'player'),
            ('Sam', 'Anderson', 'sam.anderson@football.com', 'player'),
            ('Riley', 'Thomas', 'riley.thomas@football.com', 'player'),
            ('Casey', 'Martinez', 'casey.martinez@football.com', 'player'),
            ('Jamie', 'Garcia', 'jamie.garcia@football.com', 'player'),
        ]
        
        # Host/Referee
        host_data = [
            ('David', 'Referee', 'david.referee@football.com', 'host'),
        ]
        
        all_user_data = coach_data + player_data + host_data
        
        for first_name, last_name, email, role in all_user_data:
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    'first_name': first_name,
                    'last_name': last_name,
                    'role': role,
                }
            )
            if created:
                user.set_password('password123')
                user.save()
            users.append(user)
        
        return users

    def create_teams(self, users):
        """Create test teams"""
        self.stdout.write('Creating teams...')
        
        teams_data = [
            ('Thunder', 'Global League', users[0]),  # Coach John
            ('Lightning', 'Global League', users[1]),  # Coach Sarah
            ('Warriors', 'Premier League', users[0]),  # Coach John
            ('Champions', 'Premier League', users[1]),  # Coach Sarah
        ]
        
        teams = []
        for name, league, creator in teams_data:
            team, created = Team.objects.get_or_create(
                name=name,
                defaults={
                    'league': league,
                    'created_by': creator,
                }
            )
            teams.append(team)
        
        return teams

    def create_players(self, users, teams):
        """Create test players"""
        self.stdout.write('Creating players...')
        
        positions = ['Forward', 'Midfielder', 'Defender', 'Goalkeeper']
        players = []
        
        # Get player users (skip coaches and host)
        player_users = [u for u in users if u.role == 'player']
        
        for i, user in enumerate(player_users):
            # Distribute players across teams
            team = teams[i % len(teams)]
            jersey = (i % 11) + 1
            position = positions[i % len(positions)]
            
            player, created = Player.objects.get_or_create(
                user=user,
                defaults={
                    'team': team,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'jersey_number': jersey,
                    'position': position,
                }
            )
            players.append(player)
        
        return players

    def create_matches(self, teams):
        """Create test matches"""
        self.stdout.write('Creating matches...')
        
        matches = []
        statuses = ['ready', 'ready', 'ready', 'processing', 'pending']
        
        for i in range(5):
            date = timezone.now() - timedelta(days=i*7)
            
            match, created = Match.objects.get_or_create(
                team=teams[i % len(teams)],
                date=date,
                defaults={
                    'opponent_name': teams[(i + 1) % len(teams)].name,
                    'location': f'Stadium {i+1}',
                    'home_score': random.randint(0, 5),
                    'away_score': random.randint(0, 5),
                    'status': statuses[i % len(statuses)],
                }
            )
            matches.append(match)
        
        return matches

    def create_match_awards(self, matches, players):
        """Create match awards"""
        self.stdout.write('Creating match awards...')
        
        award_types = [
            'man_of_the_match',
            'most_passes',
            'most_dribbles',
            'most_tackles',
            'most_active'
        ]
        
        # Only create awards for ready matches
        ready_matches = [m for m in matches if m.status == 'ready']
        
        for match in ready_matches[:3]:  # First 3 ready matches
            for award_type in random.sample(award_types, 3):  # 3 random awards per match
                player = random.choice(players)
                
                MatchAward.objects.get_or_create(
                    match=match,
                    award_type=award_type,
                    defaults={
                        'player': player,
                        'stat_value': random.randint(5, 50),
                        'description': f'Outstanding performance in {match}',
                        'is_ai_generated': random.choice([True, False]),
                    }
                )

    def create_player_stats(self, matches, players):
        """Create player statistics"""
        self.stdout.write('Creating player stats...')
        
        # Only create stats for ready matches
        ready_matches = [m for m in matches if m.status == 'ready']
        
        for match in ready_matches:
            # Create stats for random players
            match_players = random.sample(players, min(6, len(players)))
            
            for player in match_players:
                PlayerStats.objects.get_or_create(
                    player=player,
                    match=match,
                    defaults={
                        'distance_covered': round(random.uniform(8.0, 12.0), 2),
                        'top_speed': round(random.uniform(25.0, 35.0), 2),
                        'sprints': random.randint(10, 40),
                        'minutes_played': random.randint(45, 90),
                        'goals': random.randint(0, 3),
                        'assists': random.randint(0, 2),
                        'shots': random.randint(0, 8),
                        'shots_on_target': random.randint(0, 4),
                        'passes': random.randint(20, 80),
                        'pass_accuracy': round(random.uniform(65.0, 95.0), 2),
                    }
                )

    def create_team_stats(self, matches, teams):
        """Create team statistics"""
        self.stdout.write('Creating team stats...')
        
        # Only create stats for ready matches
        ready_matches = [m for m in matches if m.status == 'ready']
        
        for match in ready_matches:
            team = match.team
            
            TeamStats.objects.get_or_create(
                team=team,
                match=match,
                defaults={
                    'possession_proxy': round(random.uniform(40.0, 60.0), 2),
                    'total_passes': random.randint(200, 600),
                    'pass_accuracy': round(random.uniform(70.0, 90.0), 2),
                    'shots': random.randint(5, 20),
                    'shots_on_target': random.randint(2, 10),
                    'corners': random.randint(2, 12),
                    'fouls': random.randint(5, 20),
                    'offsides': random.randint(0, 8),
                    'final_third_entries': random.randint(20, 60),
                }
            )

