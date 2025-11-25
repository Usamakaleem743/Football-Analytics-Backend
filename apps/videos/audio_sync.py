"""
Audio synchronization service for multi-camera video sync
"""
import os
import tempfile
import numpy as np
from scipy import signal
from scipy.io import wavfile
import logging
from typing import List, Dict, Tuple, Optional

logger = logging.getLogger(__name__)


class AudioSyncService:
    """Service for synchronizing videos using audio cross-correlation"""
    
    def __init__(self):
        self.temp_dir = tempfile.gettempdir()
        self.sample_rate = 16000  # Standard sample rate for processing
    
    def load_audio(self, audio_path: str) -> np.ndarray:
        """
        Load audio file and return as numpy array
        
        Args:
            audio_path: Path to audio file (WAV format)
            
        Returns:
            Audio data as numpy array
        """
        try:
            rate, data = wavfile.read(audio_path)
            
            # Convert to mono if stereo
            if len(data.shape) > 1:
                data = data.mean(axis=1)
            
            # Convert to float and normalize
            data = data.astype(np.float32)
            data = data / np.max(np.abs(data))
            
            # Resample if needed
            if rate != self.sample_rate:
                from scipy.signal import resample
                num_samples = int(len(data) * self.sample_rate / rate)
                data = resample(data, num_samples)
            
            return data
            
        except Exception as e:
            logger.error(f"Error loading audio: {e}")
            return np.array([])
    
    def compute_cross_correlation(self, audio1: np.ndarray, audio2: np.ndarray) -> Tuple[float, float]:
        """
        Compute cross-correlation between two audio signals
        
        Args:
            audio1: First audio signal
            audio2: Second audio signal
            
        Returns:
            Tuple of (offset_seconds, confidence)
        """
        try:
            # Use shorter signal length for efficiency
            max_length = min(len(audio1), len(audio2), self.sample_rate * 300)  # Max 5 minutes
            audio1 = audio1[:max_length]
            audio2 = audio2[:max_length]
            
            # Compute cross-correlation
            correlation = signal.correlate(audio2, audio1, mode='full', method='fft')
            
            # Find peak
            lags = signal.correlation_lags(len(audio2), len(audio1), mode='full')
            lag = lags[np.argmax(correlation)]
            
            # Convert lag to seconds
            offset_seconds = lag / self.sample_rate
            
            # Calculate confidence (normalized correlation at peak)
            confidence = np.max(correlation) / (len(audio1) * np.std(audio1) * np.std(audio2))
            confidence = min(1.0, max(0.0, confidence))  # Clamp to [0, 1]
            
            logger.info(f"Cross-correlation: offset={offset_seconds:.3f}s, confidence={confidence:.3f}")
            return offset_seconds, confidence
            
        except Exception as e:
            logger.error(f"Error computing cross-correlation: {e}")
            return 0.0, 0.0
    
    def sync_videos(self, video_paths: List[str], temp_dir: Optional[str] = None) -> List[Dict]:
        """
        Synchronize multiple videos using audio cross-correlation
        
        Args:
            video_paths: List of video file paths
            temp_dir: Temporary directory for audio files
            
        Returns:
            List of sync info dicts with offsets for each video
        """
        from apps.videos.services import video_service
        
        if temp_dir is None:
            temp_dir = self.temp_dir
        
        try:
            # Extract audio from all videos
            audio_files = []
            audio_data = []
            
            logger.info(f"Extracting audio from {len(video_paths)} videos")
            for i, video_path in enumerate(video_paths):
                audio_path = os.path.join(temp_dir, f'audio_{i}.wav')
                
                if video_service.extract_audio(video_path, audio_path):
                    audio_files.append(audio_path)
                    audio = self.load_audio(audio_path)
                    audio_data.append(audio)
                else:
                    logger.warning(f"Failed to extract audio from {video_path}")
                    audio_files.append(None)
                    audio_data.append(None)
            
            # Use first video with audio as reference
            reference_idx = next((i for i, a in enumerate(audio_data) if a is not None), None)
            
            if reference_idx is None:
                logger.error("No videos with audio found")
                return []
            
            logger.info(f"Using video {reference_idx} as reference")
            reference_audio = audio_data[reference_idx]
            
            # Calculate offsets for all videos
            sync_results = []
            for i, (video_path, audio) in enumerate(zip(video_paths, audio_data)):
                if audio is None:
                    # No audio, assume no offset
                    sync_results.append({
                        'video_path': video_path,
                        'camera_angle': i + 1,
                        'offset_seconds': 0.0,
                        'confidence': 0.0,
                        'is_reference': False,
                        'has_audio': False,
                    })
                    continue
                
                if i == reference_idx:
                    # Reference video has zero offset
                    sync_results.append({
                        'video_path': video_path,
                        'camera_angle': i + 1,
                        'offset_seconds': 0.0,
                        'confidence': 1.0,
                        'is_reference': True,
                        'has_audio': True,
                    })
                else:
                    # Calculate offset relative to reference
                    offset, confidence = self.compute_cross_correlation(reference_audio, audio)
                    sync_results.append({
                        'video_path': video_path,
                        'camera_angle': i + 1,
                        'offset_seconds': offset,
                        'confidence': confidence,
                        'is_reference': False,
                        'has_audio': True,
                    })
            
            # Clean up temp audio files
            for audio_file in audio_files:
                if audio_file and os.path.exists(audio_file):
                    try:
                        os.remove(audio_file)
                    except:
                        pass
            
            logger.info(f"Video synchronization complete")
            return sync_results
            
        except Exception as e:
            logger.error(f"Error synchronizing videos: {e}")
            return []
    
    def apply_sync_offset(self, input_path: str, output_path: str,
                         offset_seconds: float) -> bool:
        """
        Apply sync offset to video by trimming or padding
        
        Args:
            input_path: Input video path
            output_path: Output video path
            offset_seconds: Offset in seconds (positive = delay, negative = trim start)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            import ffmpeg
            
            if offset_seconds == 0:
                # No offset needed, just copy
                import shutil
                shutil.copy2(input_path, output_path)
                return True
            
            if offset_seconds > 0:
                # Add delay by prepending black frames
                (
                    ffmpeg
                    .input(input_path)
                    .filter('tpad', start_duration=offset_seconds)
                    .output(output_path, codec='copy')
                    .overwrite_output()
                    .run(capture_stdout=True, capture_stderr=True)
                )
            else:
                # Trim start
                trim_start = abs(offset_seconds)
                (
                    ffmpeg
                    .input(input_path, ss=trim_start)
                    .output(output_path, codec='copy')
                    .overwrite_output()
                    .run(capture_stdout=True, capture_stderr=True)
                )
            
            logger.info(f"Applied sync offset: {offset_seconds}s")
            return True
            
        except Exception as e:
            logger.error(f"Error applying sync offset: {e}")
            return False


# Singleton instance
audio_sync_service = AudioSyncService()





