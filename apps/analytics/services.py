"""
Analytics generation service for player and team statistics
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns
from typing import List, Dict, Optional, Tuple
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class AnalyticsService:
    """Service for generating player and team analytics"""
    
    def __init__(self):
        self.pitch_length = 105  # meters
        self.pitch_width = 68   # meters
        sns.set_style("whitegrid")
    
    def generate_player_heatmap(self, positions: List[Tuple[float, float]],
                                output_path: str, player_name: str = "Player") -> bool:
        """
        Generate player heatmap from position data
        
        Args:
            positions: List of (x, y) positions in meters
            output_path: Output file path for PNG
            player_name: Player name for title
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if not positions:
                logger.warning("No position data provided")
                return False
            
            # Convert to numpy array
            positions = np.array(positions)
            x = positions[:, 0]
            y = positions[:, 1]
            
            # Create figure
            fig, ax = plt.subplots(figsize=(12, 8))
            
            # Draw pitch
            self._draw_pitch(ax)
            
            # Generate 2D histogram/heatmap
            heatmap, xedges, yedges = np.histogram2d(
                x, y,
                bins=(20, 14),
                range=[[0, self.pitch_length], [0, self.pitch_width]]
            )
            
            # Plot heatmap
            extent = [0, self.pitch_length, 0, self.pitch_width]
            im = ax.imshow(
                heatmap.T,
                extent=extent,
                origin='lower',
                cmap='YlOrRd',
                alpha=0.7,
                interpolation='gaussian'
            )
            
            # Add colorbar
            cbar = plt.colorbar(im, ax=ax)
            cbar.set_label('Activity Density', rotation=270, labelpad=20)
            
            # Styling
            ax.set_title(f'{player_name} - Heat Map', fontsize=16, fontweight='bold')
            ax.set_xlabel('Length (m)', fontsize=12)
            ax.set_ylabel('Width (m)', fontsize=12)
            
            # Save
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            plt.tight_layout()
            plt.savefig(output_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            logger.info(f"Generated player heatmap: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error generating player heatmap: {e}")
            return False
    
    def generate_team_heatmap(self, player_positions: Dict[str, List[Tuple[float, float]]],
                             output_path: str, team_name: str = "Team") -> bool:
        """
        Generate team heatmap from multiple players
        
        Args:
            player_positions: Dict of player_name -> list of positions
            output_path: Output file path for PNG
            team_name: Team name for title
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if not player_positions:
                logger.warning("No player position data provided")
                return False
            
            # Aggregate all positions
            all_positions = []
            for positions in player_positions.values():
                all_positions.extend(positions)
            
            if not all_positions:
                return False
            
            # Convert to numpy array
            positions = np.array(all_positions)
            x = positions[:, 0]
            y = positions[:, 1]
            
            # Create figure
            fig, ax = plt.subplots(figsize=(12, 8))
            
            # Draw pitch
            self._draw_pitch(ax)
            
            # Generate heatmap
            heatmap, xedges, yedges = np.histogram2d(
                x, y,
                bins=(20, 14),
                range=[[0, self.pitch_length], [0, self.pitch_width]]
            )
            
            # Plot heatmap
            extent = [0, self.pitch_length, 0, self.pitch_width]
            im = ax.imshow(
                heatmap.T,
                extent=extent,
                origin='lower',
                cmap='Blues',
                alpha=0.7,
                interpolation='gaussian'
            )
            
            # Add colorbar
            cbar = plt.colorbar(im, ax=ax)
            cbar.set_label('Team Activity Density', rotation=270, labelpad=20)
            
            # Styling
            ax.set_title(f'{team_name} - Team Heat Map', fontsize=16, fontweight='bold')
            ax.set_xlabel('Length (m)', fontsize=12)
            ax.set_ylabel('Width (m)', fontsize=12)
            
            # Save
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            plt.tight_layout()
            plt.savefig(output_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            logger.info(f"Generated team heatmap: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error generating team heatmap: {e}")
            return False
    
    def generate_shot_map(self, shots: List[Dict], output_path: str,
                         team_name: str = "Team") -> bool:
        """
        Generate shot map visualization
        
        Args:
            shots: List of shot dicts with 'x', 'y', 'outcome' (goal/on_target/off_target)
            output_path: Output file path for PNG
            team_name: Team name for title
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if not shots:
                logger.warning("No shot data provided")
                return False
            
            # Create figure
            fig, ax = plt.subplots(figsize=(12, 8))
            
            # Draw half pitch (attacking half only)
            self._draw_pitch(ax, half=True)
            
            # Categorize shots
            goals = [s for s in shots if s.get('outcome') == 'goal']
            on_target = [s for s in shots if s.get('outcome') == 'on_target']
            off_target = [s for s in shots if s.get('outcome') == 'off_target']
            
            # Plot shots
            if goals:
                x = [s['x'] for s in goals]
                y = [s['y'] for s in goals]
                ax.scatter(x, y, c='green', s=200, marker='o', edgecolors='darkgreen',
                          linewidths=2, label='Goals', alpha=0.8, zorder=3)
            
            if on_target:
                x = [s['x'] for s in on_target]
                y = [s['y'] for s in on_target]
                ax.scatter(x, y, c='yellow', s=150, marker='o', edgecolors='orange',
                          linewidths=2, label='On Target', alpha=0.7, zorder=2)
            
            if off_target:
                x = [s['x'] for s in off_target]
                y = [s['y'] for s in off_target]
                ax.scatter(x, y, c='red', s=100, marker='x', linewidths=2,
                          label='Off Target', alpha=0.6, zorder=1)
            
            # Styling
            ax.set_title(f'{team_name} - Shot Map', fontsize=16, fontweight='bold')
            ax.set_xlabel('Length (m)', fontsize=12)
            ax.set_ylabel('Width (m)', fontsize=12)
            ax.legend(loc='upper left', fontsize=10)
            
            # Save
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            plt.tight_layout()
            plt.savefig(output_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            logger.info(f"Generated shot map: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error generating shot map: {e}")
            return False
    
    def calculate_player_stats(self, positions: List[Tuple[float, float, float]],
                              events: List[Dict]) -> Dict:
        """
        Calculate player statistics from tracking data
        
        Args:
            positions: List of (x, y, timestamp) tuples
            events: List of event dicts
            
        Returns:
            Dictionary of calculated stats
        """
        try:
            if not positions:
                return {}
            
            positions = np.array(positions)
            
            # Calculate distance covered
            distances = []
            for i in range(1, len(positions)):
                dx = positions[i][0] - positions[i-1][0]
                dy = positions[i][1] - positions[i-1][1]
                dist = np.sqrt(dx**2 + dy**2)
                distances.append(dist)
            
            total_distance = sum(distances) / 1000  # Convert to km
            
            # Calculate sprints (speed > 7 m/s)
            speeds = []
            for i in range(1, len(positions)):
                dt = positions[i][2] - positions[i-1][2]
                if dt > 0:
                    dx = positions[i][0] - positions[i-1][0]
                    dy = positions[i][1] - positions[i-1][1]
                    dist = np.sqrt(dx**2 + dy**2)
                    speed = dist / dt
                    speeds.append(speed)
            
            top_speed = max(speeds) * 3.6 if speeds else 0  # Convert to km/h
            sprint_count = sum(1 for s in speeds if s > 7)  # Count sprints > 7 m/s
            
            # Calculate time in zones
            defensive_time = sum(1 for p in positions if p[0] < self.pitch_length / 3)
            midfield_time = sum(1 for p in positions if self.pitch_length / 3 <= p[0] < 2 * self.pitch_length / 3)
            attacking_time = sum(1 for p in positions if p[0] >= 2 * self.pitch_length / 3)
            
            total_time = len(positions)
            
            return {
                'distance_covered': round(total_distance, 2),
                'top_speed': round(top_speed, 1),
                'sprint_count': sprint_count,
                'minutes_played': round(total_time / 60, 1) if total_time else 0,
                'defensive_time_pct': round(100 * defensive_time / total_time, 1) if total_time else 0,
                'midfield_time_pct': round(100 * midfield_time / total_time, 1) if total_time else 0,
                'attacking_time_pct': round(100 * attacking_time / total_time, 1) if total_time else 0,
            }
            
        except Exception as e:
            logger.error(f"Error calculating player stats: {e}")
            return {}
    
    def _draw_pitch(self, ax, half: bool = False):
        """Draw football pitch on matplotlib axis"""
        
        pitch_length = self.pitch_length / 2 if half else self.pitch_length
        pitch_width = self.pitch_width
        
        # Pitch outline
        ax.plot([0, pitch_length, pitch_length, 0, 0],
               [0, 0, pitch_width, pitch_width, 0],
               color='white', linewidth=2)
        
        # Set limits and aspect
        ax.set_xlim(-5, pitch_length + 5)
        ax.set_ylim(-5, pitch_width + 5)
        ax.set_aspect('equal')
        
        # Remove ticks
        ax.set_xticks([])
        ax.set_yticks([])
        
        # Green background
        ax.set_facecolor('#2d5016')
        
        if not half:
            # Center line
            ax.plot([pitch_length/2, pitch_length/2], [0, pitch_width],
                   color='white', linewidth=2)
            
            # Center circle
            circle = plt.Circle((pitch_length/2, pitch_width/2), 9.15,
                               fill=False, color='white', linewidth=2)
            ax.add_artist(circle)
            
            # Center spot
            ax.plot(pitch_length/2, pitch_width/2, 'o', color='white', markersize=4)
        
        # Penalty areas
        start_x = pitch_length - 16.5 if half else pitch_length - 16.5
        ax.plot([start_x, pitch_length, pitch_length, start_x, start_x],
               [(pitch_width - 40.32)/2, (pitch_width - 40.32)/2,
                (pitch_width + 40.32)/2, (pitch_width + 40.32)/2,
                (pitch_width - 40.32)/2],
               color='white', linewidth=2)
        
        # Goal areas
        start_x = pitch_length - 5.5 if half else pitch_length - 5.5
        ax.plot([start_x, pitch_length, pitch_length, start_x, start_x],
               [(pitch_width - 18.32)/2, (pitch_width - 18.32)/2,
                (pitch_width + 18.32)/2, (pitch_width + 18.32)/2,
                (pitch_width - 18.32)/2],
               color='white', linewidth=2)
        
        # Goal
        ax.plot([pitch_length, pitch_length],
               [(pitch_width - 7.32)/2, (pitch_width + 7.32)/2],
               color='white', linewidth=4)


# Singleton instance
analytics_service = AnalyticsService()





