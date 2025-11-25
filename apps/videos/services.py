"""
Video processing services
"""
import os
import tempfile
import subprocess
from pathlib import Path
from typing import List, Dict, Tuple, Optional
import logging

logger = logging.getLogger(__name__)


class VideoProcessingService:
    """Service for video processing operations"""
    
    def __init__(self):
        self.temp_dir = tempfile.gettempdir()
    
    def get_video_info(self, video_path: str) -> Dict:
        """
        Get video metadata using ffprobe
        
        Args:
            video_path: Path to video file
            
        Returns:
            Dictionary with video info (duration, resolution, etc.)
        """
        try:
            import ffmpeg
            
            probe = ffmpeg.probe(video_path)
            video_stream = next((stream for stream in probe['streams'] if stream['codec_type'] == 'video'), None)
            audio_stream = next((stream for stream in probe['streams'] if stream['codec_type'] == 'audio'), None)
            
            return {
                'duration': float(probe['format']['duration']),
                'size': int(probe['format']['size']),
                'bit_rate': int(probe['format'].get('bit_rate', 0)),
                'width': int(video_stream['width']) if video_stream else 0,
                'height': int(video_stream['height']) if video_stream else 0,
                'fps': eval(video_stream['r_frame_rate']) if video_stream else 0,
                'codec': video_stream['codec_name'] if video_stream else None,
                'has_audio': audio_stream is not None,
                'audio_codec': audio_stream['codec_name'] if audio_stream else None,
            }
        except Exception as e:
            logger.error(f"Error getting video info: {e}")
            return {}
    
    def extract_audio(self, video_path: str, output_path: str) -> bool:
        """
        Extract audio track from video
        
        Args:
            video_path: Path to video file
            output_path: Path for output audio file
            
        Returns:
            True if successful, False otherwise
        """
        try:
            import ffmpeg
            
            (
                ffmpeg
                .input(video_path)
                .output(output_path, acodec='pcm_s16le', ac=1, ar='16000')
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True)
            )
            return True
        except Exception as e:
            logger.error(f"Error extracting audio: {e}")
            return False
    
    def stitch_videos_grid(self, video_paths: List[str], output_path: str, 
                          layout: str = '2x2', quality: str = 'standard') -> bool:
        """
        Stitch multiple videos into a grid layout
        
        Args:
            video_paths: List of video file paths
            output_path: Output file path
            layout: Grid layout (2x2, 3x2, etc.)
            quality: Quality preset (standard, high)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            import ffmpeg
            
            rows, cols = map(int, layout.split('x'))
            num_videos = len(video_paths)
            
            if num_videos > rows * cols:
                logger.warning(f"Too many videos ({num_videos}) for layout {layout}")
                num_videos = rows * cols
                video_paths = video_paths[:num_videos]
            
            # Create input streams
            inputs = [ffmpeg.input(path) for path in video_paths]
            
            # Get video dimensions from first video
            info = self.get_video_info(video_paths[0])
            base_width = info['width']
            base_height = info['height']
            
            # Scale all videos to same size
            scaled = []
            for i, inp in enumerate(inputs):
                scaled.append(
                    inp.video.filter('scale', base_width, base_height)
                )
            
            # Pad videos if needed to fill grid
            while len(scaled) < rows * cols:
                # Create a black frame
                black = ffmpeg.input(
                    f'color=c=black:s={base_width}x{base_height}:d={info["duration"]}',
                    f='lavfi'
                )
                scaled.append(black.video)
            
            # Create grid rows
            grid_rows = []
            for r in range(rows):
                row_start = r * cols
                row_end = row_start + cols
                row_videos = scaled[row_start:row_end]
                
                # Horizontally stack videos in this row
                if len(row_videos) > 1:
                    row = ffmpeg.filter(row_videos, 'hstack', inputs=len(row_videos))
                else:
                    row = row_videos[0]
                grid_rows.append(row)
            
            # Vertically stack all rows
            if len(grid_rows) > 1:
                grid = ffmpeg.filter(grid_rows, 'vstack', inputs=len(grid_rows))
            else:
                grid = grid_rows[0]
            
            # Set encoding parameters based on quality
            if quality == 'high':
                crf = 18
                preset = 'slow'
            else:
                crf = 23
                preset = 'medium'
            
            # Output with audio from first video
            (
                ffmpeg
                .output(
                    grid,
                    inputs[0].audio,
                    output_path,
                    vcodec='libx264',
                    crf=crf,
                    preset=preset,
                    acodec='aac',
                    audio_bitrate='192k'
                )
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True)
            )
            
            logger.info(f"Successfully stitched {num_videos} videos into {layout} grid")
            return True
            
        except Exception as e:
            logger.error(f"Error stitching videos: {e}")
            return False
    
    def apply_quality_enhancements(self, input_path: str, output_path: str,
                                   stabilize: bool = True, denoise: bool = True) -> bool:
        """
        Apply quality enhancements to video
        
        Args:
            input_path: Input video path
            output_path: Output video path
            stabilize: Apply video stabilization
            denoise: Apply denoising filter
            
        Returns:
            True if successful, False otherwise
        """
        try:
            import ffmpeg
            
            stream = ffmpeg.input(input_path)
            
            # Apply filters
            filters = []
            
            if stabilize:
                # Video stabilization using vidstab
                filters.append('vidstabdetect=shakiness=10:accuracy=15')
                
                # First pass - detect motion
                detect_log = os.path.join(self.temp_dir, 'transforms.trf')
                (
                    stream
                    .output('/dev/null', vf='vidstabdetect=shakiness=10:accuracy=15', f='null')
                    .overwrite_output()
                    .run(capture_stdout=True, capture_stderr=True)
                )
                
                # Second pass - transform
                filters.append(f'vidstabtransform=input={detect_log}:zoom=0:smoothing=30')
            
            if denoise:
                # High quality 3D denoiser
                filters.append('hqdn3d=4:3:6:4.5')
            
            # Combine filters
            filter_string = ','.join(filters) if filters else None
            
            # Output
            output_args = {
                'vcodec': 'libx264',
                'crf': 18,
                'preset': 'slow',
                'acodec': 'aac',
                'audio_bitrate': '192k'
            }
            
            if filter_string:
                output_args['vf'] = filter_string
            
            (
                stream
                .output(output_path, **output_args)
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True)
            )
            
            logger.info(f"Applied quality enhancements to video")
            return True
            
        except Exception as e:
            logger.error(f"Error applying quality enhancements: {e}")
            return False
    
    def package_as_hls(self, input_path: str, output_dir: str,
                       segment_time: int = 10) -> Optional[str]:
        """
        Package video as HLS for adaptive streaming
        
        Args:
            input_path: Input video path
            output_dir: Output directory for HLS files
            segment_time: Length of each segment in seconds
            
        Returns:
            Path to .m3u8 playlist file, or None if failed
        """
        try:
            import ffmpeg
            
            # Create output directory
            Path(output_dir).mkdir(parents=True, exist_ok=True)
            
            playlist_path = os.path.join(output_dir, 'playlist.m3u8')
            segment_pattern = os.path.join(output_dir, 'segment%03d.ts')
            
            (
                ffmpeg
                .input(input_path)
                .output(
                    playlist_path,
                    codec='copy',
                    f='hls',
                    hls_time=segment_time,
                    hls_list_size=0,
                    hls_segment_filename=segment_pattern,
                    start_number=0
                )
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True)
            )
            
            logger.info(f"Packaged video as HLS: {playlist_path}")
            return playlist_path
            
        except Exception as e:
            logger.error(f"Error packaging as HLS: {e}")
            return None
    
    def extract_frames(self, video_path: str, output_dir: str,
                       fps: float = 1.0, format: str = 'jpg') -> List[str]:
        """
        Extract frames from video
        
        Args:
            video_path: Input video path
            output_dir: Output directory for frames
            fps: Frames per second to extract
            format: Output image format (jpg, png)
            
        Returns:
            List of extracted frame paths
        """
        try:
            import ffmpeg
            
            Path(output_dir).mkdir(parents=True, exist_ok=True)
            
            output_pattern = os.path.join(output_dir, f'frame_%04d.{format}')
            
            (
                ffmpeg
                .input(video_path)
                .filter('fps', fps=fps)
                .output(output_pattern, **{'q:v': 2})
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True)
            )
            
            # Get list of extracted frames
            frames = sorted([
                os.path.join(output_dir, f)
                for f in os.listdir(output_dir)
                if f.endswith(f'.{format}')
            ])
            
            logger.info(f"Extracted {len(frames)} frames from video")
            return frames
            
        except Exception as e:
            logger.error(f"Error extracting frames: {e}")
            return []
    
    def cut_clip(self, input_path: str, output_path: str,
                start_time: float, end_time: float) -> bool:
        """
        Cut a clip from video
        
        Args:
            input_path: Input video path
            output_path: Output clip path
            start_time: Start time in seconds
            end_time: End time in seconds
            
        Returns:
            True if successful, False otherwise
        """
        try:
            import ffmpeg
            
            duration = end_time - start_time
            
            (
                ffmpeg
                .input(input_path, ss=start_time, t=duration)
                .output(output_path, codec='copy')
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True)
            )
            
            logger.info(f"Cut clip: {start_time}s to {end_time}s")
            return True
            
        except Exception as e:
            logger.error(f"Error cutting clip: {e}")
            return False


# Singleton instance
video_service = VideoProcessingService()





