#!/usr/bin/env python
"""
FFmpeg Test Script - Test all video processing functions
"""
import os
import sys
import tempfile

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django
django.setup()

from apps.videos.services import video_service
from apps.videos.audio_sync import audio_sync_service

# ====================================
# CONFIGURATION - UPDATE THESE PATHS!
# ====================================

# Update these with paths to your test videos
TEST_VIDEO_1 = "/path/to/test/video1.mp4"  # Update this!
TEST_VIDEO_2 = "/path/to/test/video2.mp4"  # Update this!

# Or use command line arguments
if len(sys.argv) > 1:
    TEST_VIDEO_1 = sys.argv[1]
if len(sys.argv) > 2:
    TEST_VIDEO_2 = sys.argv[2]


def check_file_exists(path):
    """Check if file exists"""
    if not os.path.exists(path):
        print(f"❌ File not found: {path}")
        print(f"\n💡 Usage: python {sys.argv[0]} <video1.mp4> <video2.mp4>")
        return False
    return True


def test_video_info():
    """Test getting video info"""
    print("\n" + "="*60)
    print("TEST 1: Get Video Info")
    print("="*60)
    
    if not check_file_exists(TEST_VIDEO_1):
        return False
    
    try:
        info = video_service.get_video_info(TEST_VIDEO_1)
        
        print(f"✅ Video Info Retrieved:")
        print(f"   Duration: {info.get('duration', 0):.2f} seconds")
        print(f"   Resolution: {info.get('width', 0)}x{info.get('height', 0)}")
        print(f"   FPS: {info.get('fps', 0):.2f}")
        print(f"   Codec: {info.get('codec', 'unknown')}")
        print(f"   Has Audio: {info.get('has_audio', False)}")
        print(f"   File Size: {info.get('size', 0) / 1024 / 1024:.2f} MB")
        
        return True
    except Exception as e:
        print(f"❌ FAILED: {e}")
        return False


def test_audio_extraction():
    """Test audio extraction"""
    print("\n" + "="*60)
    print("TEST 2: Extract Audio")
    print("="*60)
    
    if not check_file_exists(TEST_VIDEO_1):
        return False
    
    try:
        audio_path = os.path.join(tempfile.gettempdir(), 'test_audio.wav')
        
        success = video_service.extract_audio(TEST_VIDEO_1, audio_path)
        
        if success and os.path.exists(audio_path):
            file_size = os.path.getsize(audio_path)
            print(f"✅ Audio Extracted Successfully")
            print(f"   Output: {audio_path}")
            print(f"   Size: {file_size / 1024:.2f} KB")
            
            # Cleanup
            os.remove(audio_path)
            return True
        else:
            print("❌ FAILED: Audio extraction returned False or file not created")
            return False
            
    except Exception as e:
        print(f"❌ FAILED: {e}")
        return False


def test_video_sync():
    """Test video synchronization"""
    print("\n" + "="*60)
    print("TEST 3: Video Synchronization")
    print("="*60)
    
    if not check_file_exists(TEST_VIDEO_1) or not check_file_exists(TEST_VIDEO_2):
        print("⚠️  SKIPPED: Need 2 videos for sync test")
        return None
    
    try:
        video_paths = [TEST_VIDEO_1, TEST_VIDEO_2]
        temp_dir = tempfile.mkdtemp()
        
        print(f"🔄 Analyzing audio from {len(video_paths)} videos...")
        sync_results = audio_sync_service.sync_videos(video_paths, temp_dir)
        
        if sync_results:
            print(f"✅ Video Sync Completed")
            for result in sync_results:
                camera = result['camera_angle']
                offset = result['offset_seconds']
                confidence = result['confidence']
                is_ref = "📌 REFERENCE" if result['is_reference'] else ""
                
                print(f"   Camera {camera}: offset={offset:+.3f}s, confidence={confidence:.3f} {is_ref}")
            
            return True
        else:
            print("❌ FAILED: No sync results returned")
            return False
            
    except Exception as e:
        print(f"❌ FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_video_stitch():
    """Test video stitching"""
    print("\n" + "="*60)
    print("TEST 4: Video Stitching (Grid Layout)")
    print("="*60)
    
    if not check_file_exists(TEST_VIDEO_1) or not check_file_exists(TEST_VIDEO_2):
        print("⚠️  SKIPPED: Need 2 videos for stitch test")
        return None
    
    try:
        video_paths = [TEST_VIDEO_1, TEST_VIDEO_2]
        output_path = os.path.join(tempfile.gettempdir(), 'stitched.mp4')
        
        print(f"🔄 Stitching {len(video_paths)} videos into 1x2 grid...")
        success = video_service.stitch_videos_grid(
            video_paths, 
            output_path, 
            layout='1x2', 
            quality='standard'
        )
        
        if success and os.path.exists(output_path):
            file_size = os.path.getsize(output_path)
            print(f"✅ Video Stitched Successfully")
            print(f"   Output: {output_path}")
            print(f"   Size: {file_size / 1024 / 1024:.2f} MB")
            print(f"   Layout: 1x2 (side by side)")
            
            # Keep file for HLS test
            return output_path
        else:
            print("❌ FAILED: Video stitching returned False or file not created")
            return False
            
    except Exception as e:
        print(f"❌ FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_hls_packaging(input_video):
    """Test HLS packaging"""
    print("\n" + "="*60)
    print("TEST 5: HLS Packaging")
    print("="*60)
    
    if not input_video or not os.path.exists(input_video):
        print("⚠️  SKIPPED: No input video from previous test")
        return None
    
    try:
        output_dir = os.path.join(tempfile.gettempdir(), 'hls_output')
        
        print(f"🔄 Packaging video as HLS...")
        playlist_path = video_service.package_as_hls(input_video, output_dir, segment_time=10)
        
        if playlist_path and os.path.exists(playlist_path):
            # Count segments
            segments = [f for f in os.listdir(output_dir) if f.endswith('.ts')]
            
            print(f"✅ HLS Packaged Successfully")
            print(f"   Playlist: {playlist_path}")
            print(f"   Segments: {len(segments)} files")
            print(f"   Output Dir: {output_dir}")
            print(f"\n   📺 To test playback:")
            print(f"      1. Copy {output_dir} to a web server")
            print(f"      2. Open playlist.m3u8 in video player")
            
            return True
        else:
            print("❌ FAILED: HLS packaging returned None or file not created")
            return False
            
    except Exception as e:
        print(f"❌ FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_frame_extraction():
    """Test frame extraction"""
    print("\n" + "="*60)
    print("TEST 6: Frame Extraction")
    print("="*60)
    
    if not check_file_exists(TEST_VIDEO_1):
        return False
    
    try:
        output_dir = os.path.join(tempfile.gettempdir(), 'frames')
        
        print(f"🔄 Extracting frames (1 frame per second)...")
        frames = video_service.extract_frames(TEST_VIDEO_1, output_dir, fps=1.0)
        
        if frames:
            print(f"✅ Frames Extracted Successfully")
            print(f"   Extracted: {len(frames)} frames")
            print(f"   Output Dir: {output_dir}")
            print(f"   First Frame: {frames[0]}")
            
            # Cleanup
            import shutil
            shutil.rmtree(output_dir)
            return True
        else:
            print("❌ FAILED: No frames extracted")
            return False
            
    except Exception as e:
        print(f"❌ FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_clip_cutting():
    """Test clip cutting"""
    print("\n" + "="*60)
    print("TEST 7: Cut Clip")
    print("="*60)
    
    if not check_file_exists(TEST_VIDEO_1):
        return False
    
    try:
        output_path = os.path.join(tempfile.gettempdir(), 'clip.mp4')
        
        print(f"🔄 Cutting 10-second clip (from 5s to 15s)...")
        success = video_service.cut_clip(TEST_VIDEO_1, output_path, start_time=5.0, end_time=15.0)
        
        if success and os.path.exists(output_path):
            file_size = os.path.getsize(output_path)
            print(f"✅ Clip Cut Successfully")
            print(f"   Output: {output_path}")
            print(f"   Size: {file_size / 1024:.2f} KB")
            print(f"   Duration: 10 seconds")
            
            # Cleanup
            os.remove(output_path)
            return True
        else:
            print("❌ FAILED: Clip cutting returned False or file not created")
            return False
            
    except Exception as e:
        print(f"❌ FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests"""
    print("\n" + "🎬"*30)
    print("   FFMPEG VIDEO PROCESSING TEST SUITE")
    print("🎬"*30)
    
    print(f"\n📹 Test Video 1: {TEST_VIDEO_1}")
    print(f"📹 Test Video 2: {TEST_VIDEO_2}")
    
    if not check_file_exists(TEST_VIDEO_1):
        print("\n❌ ERROR: Please update TEST_VIDEO_1 path in this script!")
        print(f"   Or run: python {sys.argv[0]} <video1.mp4> <video2.mp4>")
        sys.exit(1)
    
    results = {}
    
    # Run tests
    results['video_info'] = test_video_info()
    results['audio_extraction'] = test_audio_extraction()
    results['video_sync'] = test_video_sync()
    
    # Stitch test (returns path for HLS test)
    stitched_path = test_video_stitch()
    results['video_stitch'] = bool(stitched_path)
    
    # HLS test (uses stitched video)
    results['hls_packaging'] = test_hls_packaging(stitched_path)
    
    results['frame_extraction'] = test_frame_extraction()
    results['clip_cutting'] = test_clip_cutting()
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for v in results.values() if v is True)
    failed = sum(1 for v in results.values() if v is False)
    skipped = sum(1 for v in results.values() if v is None)
    total = len(results)
    
    for test_name, result in results.items():
        if result is True:
            status = "✅ PASSED"
        elif result is False:
            status = "❌ FAILED"
        else:
            status = "⚠️  SKIPPED"
        
        print(f"   {test_name:20s}: {status}")
    
    print(f"\n📊 Results: {passed}/{total} passed, {failed} failed, {skipped} skipped")
    
    if failed > 0:
        print("\n⚠️  Some tests failed. Check FFmpeg installation:")
        print("   - macOS: brew install ffmpeg")
        print("   - Ubuntu: sudo apt install ffmpeg")
        print("   - Windows: Download from https://ffmpeg.org/download.html")
        sys.exit(1)
    else:
        print("\n🎉 All tests passed! Video processing is ready!")
        sys.exit(0)


if __name__ == '__main__':
    main()

