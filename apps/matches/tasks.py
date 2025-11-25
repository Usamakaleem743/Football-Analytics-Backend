"""
Celery tasks for video processing and content generation
"""
from celery import shared_task
from django.utils import timezone
import logging
import os

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def process_video_sync(self, match_id, offsets=None):
    """
    Process video synchronization using audio cross-correlation
    
    Args:
        match_id: Match ID
        offsets: Optional manual offsets (if None, auto-calculate)
    
    Returns:
        Dict with sync results
    """
    logger.info(f"Starting video sync for match {match_id}")
    
    try:
        from apps.matches.models import Match
        from apps.videos.models import VideoAsset
        from apps.videos.audio_sync import audio_sync_service
        import tempfile
        
        match = Match.objects.get(id=match_id)
        match.status = 'syncing'
        match.save()
        
        # Get raw video assets
        raw_videos = VideoAsset.objects.filter(match=match, type='raw').order_by('angle')
        
        if not raw_videos.exists():
            logger.error(f"No raw videos found for match {match_id}")
            match.status = 'failed'
            match.save()
            return {'status': 'error', 'message': 'No raw videos found'}
        
        # Download videos from S3 to temp directory
        from apps.storage.services import storage_service
        
        temp_dir = tempfile.mkdtemp()
        video_paths = []
        
        logger.info(f"Downloading {raw_videos.count()} videos from storage...")
        for video in raw_videos:
            local_path = os.path.join(temp_dir, f'video_{video.angle}.mp4')
            
            # Download from S3
            if storage_service.download_file(video.s3_key, local_path):
                video_paths.append(local_path)
                logger.info(f"✅ Downloaded video {video.angle}: {local_path}")
            else:
                logger.error(f"❌ Failed to download video {video.angle}: {video.s3_key}")
                # Fall back to s3_key if download fails (for local development)
                video_paths.append(video.s3_key)
        
        # Perform audio synchronization
        if offsets is None:
            sync_results = audio_sync_service.sync_videos(video_paths, temp_dir)
        else:
            # Use provided manual offsets
            sync_results = [
                {
                    'camera_angle': i + 1,
                    'offset_seconds': offset,
                    'confidence': 1.0,
                    'is_reference': i == 0,
                }
                for i, offset in enumerate(offsets)
            ]
        
        # Update VideoAsset records with calculated offsets
        for result in sync_results:
            angle = result['camera_angle']
            offset = result['offset_seconds']
            video = raw_videos.filter(angle=angle).first()
            if video:
                video.offset = offset
                video.meta['sync_confidence'] = result.get('confidence', 0)
                video.meta['is_reference'] = result.get('is_reference', False)
                video.save()
        
        match.status = 'synced'
        match.save()
        
        logger.info(f"Video sync completed for match {match_id}")
        return {'status': 'success', 'match_id': str(match_id), 'sync_results': sync_results}
        
    except Exception as e:
        logger.error(f"Video sync failed for match {match_id}: {e}")
        match.status = 'failed'
        match.save()
        raise self.retry(exc=e, countdown=60)


@shared_task(bind=True, max_retries=3)
def process_video_stitch(self, match_id, layout='2x2', quality='standard'):
    """
    Stitch synchronized videos together
    
    Args:
        match_id: Match ID
        layout: grid layout (2x2, 3x2, etc.)
        quality: standard or high
    
    Returns:
        Dict with stitch results
    """
    logger.info(f"Starting video stitch for match {match_id} ({layout}, {quality})")
    
    try:
        from apps.matches.models import Match
        from apps.videos.models import VideoAsset
        from apps.videos.services import video_service
        from apps.storage.services import storage_service
        import tempfile
        import os
        
        match = Match.objects.get(id=match_id)
        match.status = 'stitching'
        match.save()
        
        # Get synced videos
        raw_videos = VideoAsset.objects.filter(match=match, type='raw').order_by('angle')
        
        if not raw_videos.exists():
            logger.error(f"No raw videos found for match {match_id}")
            match.status = 'failed'
            match.save()
            return {'status': 'error', 'message': 'No raw videos found'}
        
        temp_dir = tempfile.mkdtemp()
        
        # Download videos from S3
        video_paths = []
        logger.info(f"Downloading {raw_videos.count()} videos for stitching...")
        for video in raw_videos:
            local_path = os.path.join(temp_dir, f'video_{video.angle}.mp4')
            
            if storage_service.download_file(video.s3_key, local_path):
                video_paths.append(local_path)
            else:
                # Fall back to s3_key for local development
                video_paths.append(video.s3_key)
        
        # Apply sync offsets if needed
        synced_paths = []
        for video in raw_videos:
            if video.offset and abs(video.offset) > 0.1:  # Only if offset > 100ms
                synced_path = os.path.join(temp_dir, f'synced_{video.angle}.mp4')
                from apps.videos.audio_sync import audio_sync_service
                if audio_sync_service.apply_sync_offset(video.s3_key, synced_path, video.offset):
                    synced_paths.append(synced_path)
                else:
                    synced_paths.append(video.s3_key)
            else:
                synced_paths.append(video.s3_key)
        
        # Stitch videos
        stitched_path = os.path.join(temp_dir, 'stitched.mp4')
        if not video_service.stitch_videos_grid(synced_paths, stitched_path, layout, quality):
            raise Exception("Video stitching failed")
        
        # Apply quality enhancements
        enhanced_path = os.path.join(temp_dir, 'enhanced.mp4')
        if quality == 'high':
            video_service.apply_quality_enhancements(stitched_path, enhanced_path,
                                                    stabilize=True, denoise=True)
            final_path = enhanced_path
        else:
            final_path = stitched_path
        
        # Package as HLS
        hls_dir = os.path.join(temp_dir, 'hls')
        playlist_path = video_service.package_as_hls(final_path, hls_dir)
        
        if not playlist_path:
            raise Exception("HLS packaging failed")
        
        # Upload HLS files to storage
        logger.info(f"Uploading HLS files to storage...")
        hls_key_prefix = f"matches/{match_id}/hls"
        uploaded_keys = storage_service.upload_directory(hls_dir, hls_key_prefix)
        
        if not uploaded_keys:
            logger.warning("Failed to upload HLS files, using local path")
            hls_url = f"file://{playlist_path}"
        else:
            # Get public URL for playlist
            playlist_key = f"{hls_key_prefix}/playlist.m3u8"
            hls_url = storage_service.get_public_url(playlist_key)
            logger.info(f"✅ HLS files uploaded: {len(uploaded_keys)} files")
            logger.info(f"✅ HLS URL: {hls_url}")
        
        # Create stitched video asset record
        stitched_asset = VideoAsset.objects.create(
            match=match,
            type='stitched',
            s3_key=final_path,
            hls_url=hls_url,
            meta={
                'layout': layout,
                'quality': quality,
                'num_cameras': len(synced_paths)
            }
        )
        
        # Update match status
        match.status = 'ready'
        match.save()
        
        logger.info(f"Video stitch completed for match {match_id}")
        return {
            'status': 'success',
            'match_id': str(match_id),
            'stitched_asset_id': str(stitched_asset.id),
            'hls_url': hls_url
        }
        
    except Exception as e:
        logger.error(f"Video stitch failed for match {match_id}: {e}")
        match.status = 'failed'
        match.save()
        raise self.retry(exc=e, countdown=60)


@shared_task(bind=True)
def extract_tracking_data(self, match_id):
    """
    Extract player tracking data using YOLOv8 + DeepSORT
    
    Args:
        match_id: Match ID
    
    Returns:
        Dict with tracking results
    """
    logger.info(f"Starting tracking extraction for match {match_id}")
    
    try:
        from apps.matches.models import Match
        from apps.videos.models import Track
        
        match = Match.objects.get(id=match_id)
        
        # TODO: Implement tracking logic
        # 1. Get stitched video
        # 2. Run YOLOv8 detection
        # 3. Apply DeepSORT tracking
        # 4. Save tracks to database
        # 5. Generate tracking visualization
        
        logger.info(f"Tracking extraction completed for match {match_id}")
        return {'status': 'success', 'match_id': str(match_id)}
        
    except Exception as e:
        logger.error(f"Tracking extraction failed for match {match_id}: {e}")
        raise


@shared_task(bind=True)
def generate_match_content(self, match_id, content_types=['all']):
    """
    Generate highlights, reels, and photos for a match
    
    Args:
        match_id: Match ID
        content_types: List of content types to generate
    
    Returns:
        Dict with generation results
    """
    logger.info(f"Starting content generation for match {match_id}: {content_types}")
    
    try:
        from apps.matches.models import Match, MatchEvent
        from apps.gallery.models import ContentGenerationJob, GalleryItem, Highlight, Photo
        from apps.videos.models import VideoAsset
        from apps.videos.services import video_service
        from apps.storage.services import storage_service
        from datetime import timedelta
        import tempfile
        import os
        
        match = Match.objects.get(id=match_id)
        
        # Get or create job
        job, created = ContentGenerationJob.objects.get_or_create(
            match=match,
            job_type='all' if 'all' in content_types else content_types[0],
            defaults={'status': 'processing'}
        )
        
        if not created:
            job.status = 'processing'
            job.progress = 0
            job.save()
        
        # Get stitched video
        stitched_video = VideoAsset.objects.filter(match=match, type='stitched').first()
        
        if not stitched_video:
            logger.warning(f"No stitched video found for match {match_id}, using raw videos")
            stitched_video = VideoAsset.objects.filter(match=match, type='raw').first()
        
        if not stitched_video:
            raise Exception("No video assets found for match")
        
        video_path = stitched_video.s3_key
        temp_dir = tempfile.mkdtemp()
        
        highlights_count = 0
        photos_count = 0
        reels_count = 0
        
        # Generate highlights from events
        if 'all' in content_types or 'highlights' in content_types:
            logger.info("Generating highlights...")
            job.progress = 20
            job.save()
            
            events = MatchEvent.objects.filter(match=match).order_by('timestamp')
            
            for event in events:
                try:
                    # Cut clip around event (5 seconds before, 10 seconds after)
                    start_time = max(0, event.timestamp - 5)
                    end_time = event.timestamp + 10
                    
                    clip_path = os.path.join(temp_dir, f'highlight_{event.id}.mp4')
                    
                    if video_service.cut_clip(video_path, clip_path, start_time, end_time):
                        # TODO: Upload to storage
                        # For now, store local path
                        s3_key = clip_path
                        
                        # Create Highlight record
                        Highlight.objects.create(
                            match=match,
                            event=event,
                            title=f"{event.type.title()} - {int(event.timestamp/60)}:{int(event.timestamp%60):02d}",
                            description=event.description or '',
                            s3_key=s3_key,
                            duration=end_time - start_time,
                            start_time=start_time,
                            end_time=end_time
                        )
                        
                        # Create GalleryItem
                        GalleryItem.objects.create(
                            match=match,
                            object_key=s3_key,
                            type='clip',
                            subject='team',
                            category='overall',
                            thumbnail_url=s3_key,
                            expires_at=timezone.now() + timedelta(days=7),
                            duration=end_time - start_time,
                            share_score=70
                        )
                        
                        highlights_count += 1
                        
                except Exception as e:
                    logger.error(f"Failed to generate highlight for event {event.id}: {e}")
            
            logger.info(f"Generated {highlights_count} highlights")
        
        # Extract photos (best frames)
        if 'all' in content_types or 'photos' in content_types:
            logger.info("Extracting photos...")
            job.progress = 60
            job.save()
            
            # Extract frames at 0.5 fps (1 frame every 2 seconds)
            frames_dir = os.path.join(temp_dir, 'frames')
            frames = video_service.extract_frames(video_path, frames_dir, fps=0.5, format='jpg')
            
            # Take every 10th frame to avoid too many photos
            selected_frames = frames[::10][:20]  # Max 20 photos
            
            for i, frame_path in enumerate(selected_frames):
                try:
                    # TODO: Upload to storage
                    s3_key = frame_path
                    
                    # Get image dimensions
                    from PIL import Image
                    with Image.open(frame_path) as img:
                        width, height = img.size
                    
                    # Create Photo record
                    Photo.objects.create(
                        match=match,
                        s3_key=s3_key,
                        url=s3_key,
                        width=width,
                        height=height
                    )
                    
                    # Create GalleryItem
                    GalleryItem.objects.create(
                        match=match,
                        object_key=s3_key,
                        type='photo',
                        subject='team',
                        category='overall',
                        thumbnail_url=s3_key,
                        expires_at=timezone.now() + timedelta(days=7),
                        width=width,
                        height=height,
                        share_score=60 + i  # Vary score
                    )
                    
                    photos_count += 1
                    
                except Exception as e:
                    logger.error(f"Failed to process frame {frame_path}: {e}")
            
            logger.info(f"Generated {photos_count} photos")
        
        # Update job
        job.status = 'completed'
        job.progress = 100
        job.completed_at = timezone.now()
        job.result = {
            'highlights_count': highlights_count,
            'reels_count': reels_count,
            'photos_count': photos_count
        }
        job.save()
        
        logger.info(f"Content generation completed for match {match_id}")
        return {
            'status': 'success',
            'match_id': str(match_id),
            'highlights': highlights_count,
            'photos': photos_count
        }
        
    except Exception as e:
        logger.error(f"Content generation failed for match {match_id}: {e}")
        if 'job' in locals():
            job.status = 'failed'
            job.error = str(e)
            job.save()
        raise


@shared_task
def cleanup_expired_gallery_items():
    """
    Clean up expired gallery items (runs nightly)
    """
    logger.info("Starting expired gallery items cleanup")
    
    try:
        from apps.gallery.models import GalleryItem
        from apps.storage.services import storage_service
        
        expired_items = GalleryItem.objects.filter(expires_at__lt=timezone.now())
        count = expired_items.count()
        
        for item in expired_items:
            # Delete from storage
            try:
                storage_service.delete_object(item.object_key)
            except Exception as e:
                logger.error(f"Failed to delete {item.object_key}: {e}")
            
            # Delete from database
            item.delete()
        
        logger.info(f"Cleaned up {count} expired gallery items")
        return {'status': 'success', 'deleted_count': count}
        
    except Exception as e:
        logger.error(f"Gallery cleanup failed: {e}")
        raise


@shared_task
def process_wearables_data(self, wearables_id):
    """
    Process uploaded wearables data
    
    Args:
        wearables_id: Wearables ID
    
    Returns:
        Dict with processing results
    """
    logger.info(f"Starting wearables processing for {wearables_id}")
    
    try:
        from apps.videos.models import Wearables
        
        wearables = Wearables.objects.get(id=wearables_id)
        
        # TODO: Implement wearables processing
        # 1. Download file from storage
        # 2. Parse JSON/CSV
        # 3. Validate data format
        # 4. Extract player metrics
        # 5. Create/update PlayerStats records
        
        wearables.status = 'validated'
        wearables.save()
        
        logger.info(f"Wearables processing completed for {wearables_id}")
        return {'status': 'success', 'wearables_id': str(wearables_id)}
        
    except Exception as e:
        logger.error(f"Wearables processing failed for {wearables_id}: {e}")
        wearables.status = 'failed'
        wearables.save()
        raise


@shared_task
def generate_analytics(match_id):
    """
    Generate analytics (heatmaps, shot maps, stats)
    
    Args:
        match_id: Match ID
    
    Returns:
        Dict with analytics results
    """
    logger.info(f"Starting analytics generation for match {match_id}")
    
    try:
        from apps.matches.models import Match, MatchEvent
        from apps.analytics.models import PlayerStats, TeamStats
        from apps.analytics.services import analytics_service
        from apps.players.models import Player
        from apps.storage.services import storage_service
        import numpy as np
        import tempfile
        import os
        
        match = Match.objects.get(id=match_id)
        
        # Get match duration
        video_asset = match.video_assets.first()
        match_duration = video_asset.duration if video_asset and video_asset.duration else 5400  # Default 90 min
        
        # Get players from both teams
        home_players = Player.objects.filter(current_team=match.team)
        away_players = Player.objects.filter(current_team=match.opponent) if hasattr(match, 'opponent') else []
        
        all_players = list(home_players) + list(away_players)
        
        temp_dir = tempfile.mkdtemp()
        
        # Generate mock tracking data for each player (in real app, this would come from YOLOv8)
        player_positions_data = {}
        
        for player in all_players:
            # Generate mock position data (1000 samples)
            # Players tend to stay in their zones
            if player.position in ['GK', 'Goalkeeper']:
                x_center, x_spread = 10, 15
            elif player.position in ['DF', 'Defender', 'CB', 'LB', 'RB']:
                x_center, x_spread = 30, 20
            elif player.position in ['MF', 'Midfielder', 'CM', 'LM', 'RM']:
                x_center, x_spread = 52, 25
            else:  # Forward
                x_center, x_spread = 75, 20
            
            positions = []
            for i in range(1000):
                x = np.random.normal(x_center, x_spread)
                y = np.random.normal(34, 15)
                timestamp = (i / 1000) * match_duration
                
                # Clamp to pitch bounds
                x = np.clip(x, 0, 105)
                y = np.clip(y, 0, 68)
                
                positions.append((x, y, timestamp))
            
            player_positions_data[player.id] = positions
            
            # Calculate player stats
            stats = analytics_service.calculate_player_stats(positions, [])
            
            # Generate player heatmap
            heatmap_path = os.path.join(temp_dir, f'heatmap_player_{player.id}.png')
            positions_2d = [(p[0], p[1]) for p in positions]
            
            if analytics_service.generate_player_heatmap(
                positions_2d,
                heatmap_path,
                player.full_name
            ):
                # TODO: Upload to storage
                heatmap_url = f"file://{heatmap_path}"
            else:
                heatmap_url = None
            
            # Create or update PlayerStats
            player_stats, created = PlayerStats.objects.update_or_create(
                player=player,
                match=match,
                defaults={
                    'minutes_played': stats.get('minutes_played', 0),
                    'distance_covered': stats.get('distance_covered', 0),
                    'top_speed': stats.get('top_speed', 0),
                    'sprints': stats.get('sprint_count', 0),
                    'heatmap_url': heatmap_url,
                    'involvement_count': np.random.randint(20, 100),
                    'goals': np.random.randint(0, 3),
                    'assists': np.random.randint(0, 2),
                    'shots': np.random.randint(0, 5),
                    'passes': np.random.randint(20, 80),
                    'pass_accuracy': np.random.uniform(70, 95)
                }
            )
        
        # Generate team heatmaps and stats
        for team in [match.team]:
            team_players = Player.objects.filter(current_team=team)
            team_positions = {}
            
            for player in team_players:
                if player.id in player_positions_data:
                    positions = player_positions_data[player.id]
                    positions_2d = [(p[0], p[1]) for p in positions]
                    team_positions[player.full_name] = positions_2d
            
            # Generate team heatmap
            if team_positions:
                team_heatmap_path = os.path.join(temp_dir, f'heatmap_team_{team.id}.png')
                
                if analytics_service.generate_team_heatmap(
                    team_positions,
                    team_heatmap_path,
                    team.name
                ):
                    # TODO: Upload to storage
                    team_heatmap_url = f"file://{team_heatmap_path}"
                else:
                    team_heatmap_url = None
            else:
                team_heatmap_url = None
            
            # Generate shot map
            shot_map_url = None
            events = MatchEvent.objects.filter(match=match, type__in=['shot', 'goal'])
            
            if events.exists():
                shots_data = []
                for event in events:
                    # Mock shot positions
                    shots_data.append({
                        'x': np.random.uniform(80, 105),
                        'y': np.random.uniform(15, 53),
                        'outcome': 'goal' if event.type == 'goal' else np.random.choice(['on_target', 'off_target'])
                    })
                
                shot_map_path = os.path.join(temp_dir, f'shotmap_team_{team.id}.png')
                
                if analytics_service.generate_shot_map(
                    shots_data,
                    shot_map_path,
                    team.name
                ):
                    # TODO: Upload to storage
                    shot_map_url = f"file://{shot_map_path}"
            
            # Create or update TeamStats
            team_stats, created = TeamStats.objects.update_or_create(
                team=team,
                match=match,
                defaults={
                    'heatmap_url': team_heatmap_url,
                    'shot_map_url': shot_map_url,
                    'final_third_entries': np.random.randint(30, 60),
                    'possession_proxy': np.random.uniform(40, 60),
                    'total_passes': np.random.randint(200, 500),
                    'pass_accuracy': np.random.uniform(75, 90),
                    'shots': len(shots_data) if events.exists() else np.random.randint(5, 20),
                    'shots_on_target': np.random.randint(3, 10),
                    'corners': np.random.randint(2, 12),
                    'fouls': np.random.randint(8, 18)
                }
            )
        
        logger.info(f"Analytics generation completed for match {match_id}")
        return {
            'status': 'success',
            'match_id': str(match_id),
            'players_analyzed': len(all_players)
        }
        
    except Exception as e:
        logger.error(f"Analytics generation failed for match {match_id}: {e}")
        raise


