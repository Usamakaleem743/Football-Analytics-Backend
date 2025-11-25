#!/usr/bin/env python3
"""
Verify that all backend dependencies are installed correctly
"""
import sys

def verify_imports():
    """Test all critical imports"""
    results = []
    
    # Core Django
    try:
        import django
        results.append(("✅ Django", django.__version__))
    except ImportError as e:
        results.append(("❌ Django", str(e)))
    
    # Video Processing
    try:
        import ffmpeg
        results.append(("✅ FFmpeg Python", "OK"))
    except ImportError as e:
        results.append(("❌ FFmpeg Python", str(e)))
    
    try:
        import cv2
        results.append(("✅ OpenCV", cv2.__version__))
    except ImportError as e:
        results.append(("❌ OpenCV", str(e)))
    
    # Audio/Signal Processing
    try:
        import scipy
        results.append(("✅ SciPy", scipy.__version__))
    except ImportError as e:
        results.append(("❌ SciPy", str(e)))
    
    try:
        import numpy
        results.append(("✅ NumPy", numpy.__version__))
    except ImportError as e:
        results.append(("❌ NumPy", str(e)))
    
    try:
        import librosa
        results.append(("✅ Librosa", librosa.__version__))
    except ImportError as e:
        results.append(("❌ Librosa", str(e)))
    
    # Data & Visualization
    try:
        import pandas
        results.append(("✅ Pandas", pandas.__version__))
    except ImportError as e:
        results.append(("❌ Pandas", str(e)))
    
    try:
        import matplotlib
        results.append(("✅ Matplotlib", matplotlib.__version__))
    except ImportError as e:
        results.append(("❌ Matplotlib", str(e)))
    
    try:
        import seaborn
        results.append(("✅ Seaborn", seaborn.__version__))
    except ImportError as e:
        results.append(("❌ Seaborn", str(e)))
    
    # Async Tasks
    try:
        import celery
        results.append(("✅ Celery", celery.__version__))
    except ImportError as e:
        results.append(("❌ Celery", str(e)))
    
    try:
        import redis
        results.append(("✅ Redis", redis.__version__))
    except ImportError as e:
        results.append(("❌ Redis", str(e)))
    
    # Storage
    try:
        import boto3
        results.append(("✅ Boto3", boto3.__version__))
    except ImportError as e:
        results.append(("❌ Boto3", str(e)))
    
    # Image Processing
    try:
        from PIL import Image
        import PIL
        results.append(("✅ Pillow", PIL.__version__))
    except ImportError as e:
        results.append(("❌ Pillow", str(e)))
    
    return results


def verify_services():
    """Test that our custom services can be imported"""
    results = []
    
    try:
        import os
        import sys
        
        # Add apps to path
        backend_path = os.path.dirname(os.path.abspath(__file__))
        sys.path.insert(0, backend_path)
        
        # Try importing our services (will fail if Django not configured, but import syntax is OK)
        try:
            from apps.videos.services import video_service
            results.append(("✅ Video Service", "Import OK"))
        except Exception as e:
            if "django.core.exceptions.ImproperlyConfigured" in str(type(e).__name__):
                results.append(("✅ Video Service", "Import OK (Django not configured)"))
            else:
                results.append(("❌ Video Service", str(e)))
        
        try:
            from apps.videos.audio_sync import audio_sync_service
            results.append(("✅ Audio Sync Service", "Import OK"))
        except Exception as e:
            if "django.core.exceptions.ImproperlyConfigured" in str(type(e).__name__):
                results.append(("✅ Audio Sync Service", "Import OK (Django not configured)"))
            else:
                results.append(("❌ Audio Sync Service", str(e)))
        
        try:
            from apps.analytics.services import analytics_service
            results.append(("✅ Analytics Service", "Import OK"))
        except Exception as e:
            if "django.core.exceptions.ImproperlyConfigured" in str(type(e).__name__):
                results.append(("✅ Analytics Service", "Import OK (Django not configured)"))
            else:
                results.append(("❌ Analytics Service", str(e)))
    
    except Exception as e:
        results.append(("❌ Service Imports", str(e)))
    
    return results


def main():
    print("\n" + "="*60)
    print("🔍 BACKEND DEPENDENCY VERIFICATION")
    print("="*60 + "\n")
    
    print("📦 Core Dependencies:")
    print("-" * 60)
    for name, version in verify_imports():
        print(f"{name:<30} {version}")
    
    print("\n" + "="*60)
    print("\n💡 Verification Complete!")
    print("\n📝 Next Steps:")
    print("   1. Install FFmpeg: brew install ffmpeg")
    print("   2. Start Redis: brew services start redis")
    print("   3. Run migrations: python manage.py migrate")
    print("   4. Start Celery: celery -A config worker -l info")
    print("\n" + "="*60 + "\n")


if __name__ == "__main__":
    main()





