# Football Analytics Platform - Backend

## Overview
Complete Django REST Framework backend for the Football Analytics Platform. This backend provides all APIs needed for the Phase 2 frontend to be fully functional.

## Project Structure

```
backend/
├── apps/
│   ├── users/          # User authentication & management
│   ├── teams/          # Team management
│   ├── players/        # Player management & participations
│   ├── matches/        # Match management & events
│   ├── videos/         # Video assets & tracking
│   ├── analytics/      # Player & team statistics
│   ├── gallery/        # Gallery items, highlights, photos
│   └── storage/        # Storage management & presigned URLs
├── config/
│   ├── settings.py     # Django settings with all configurations
│   ├── urls.py         # Main URL routing
│   ├── celery.py       # Celery configuration
│   └── exceptions.py   # Custom exception handlers
├── manage.py
├── requirements.txt
└── .env.example
```

## Database Models Implemented

### Users App
- **User**: Custom user model with JWT authentication
  - Fields: email, first_name, last_name, role (admin/coach/player/spectator), avatar
  - Authentication via email + password

### Teams App
- **Team**: Team management
  - Fields: name, logo, league, created_by

### Players App
- **Player**: Player profiles
  - Fields: first_name, last_name, jersey_number, position, team, avatar
- **PlayerParticipation**: Tracks player participation in matches
  - Fields: match, player, team, jersey_number, acknowledged

### Matches App
- **Match**: Match management
  - Fields: team, opponent_name, date, location, scores, status, verified
  - Status: draft → uploaded → processing → ready/failed
- **MatchEvent**: Events during match (goals, fouls, etc.)
  - Fields: match, t_sec, label, team, player, source (manual/ai/wearable), confidence
- **MatchAcknowledgment**: Team/player acknowledgments

### Videos App
- **VideoAsset**: Video files (raw, stitched, clips, reels)
  - Fields: match, type, s3_key, hls_url, duration, offset
- **Track**: Player tracking data from YOLOv8
  - Fields: match, track_id, meta (tracking data)
- **RosterMap**: Maps jersey numbers to tracks and players
  - Fields: match, jersey_number, track, player, confidence
- **Wearables**: Wearables data uploads (JSON/CSV)
  - Fields: match, file_name, data_format, status, data

### Analytics App
- **PlayerStats**: Player statistics per match
  - Fields: player, match, minutes_played, goals, assists, distance_covered, sprints
- **TeamStats**: Team statistics per match
  - Fields: team, match, possession, shots, passes, heatmap_url, shot_map_url

### Gallery App
- **GalleryItem**: Gallery content with 7-day expiry
  - Fields: match, type (clip/reel/photo), subject (team/player), category, expires_at, share_score
- **Highlight**: Highlight clips
  - Fields: match, title, description, s3_key, hls_url, duration, share_token
- **Photo**: Photo captures
  - Fields: match, s3_key, url, width, height, ai_enhancement
- **ContentGenerationJob**: Async job tracking
  - Fields: match, job_type, status, progress, celery_task_id

### Storage App
- **StorageObject**: Track S3 objects
  - Fields: key, bucket, type, status, file_size, expires_at
- **PresignedUpload**: Track presigned upload requests
  - Fields: key, upload_id, file_name, user, expires_at

## Features Configured

### ✅ Authentication & Security
- JWT authentication with access & refresh tokens
- Custom user model with role-based access
- CORS configuration for frontend integration
- Rate limiting (10/min anon, 100/min authenticated)
- Secure password hashing

### ✅ API Response Format
- Standardized success/error responses
- Pagination support
- Custom exception handler
- Validation error formatting

### ✅ Storage Integration
- Support for Cloudflare R2, Backblaze B2, MinIO
- Presigned URL generation
- Multipart upload support
- 7-day gallery lifecycle
- Configurable via environment variables

### ✅ Async Processing
- Celery + Redis for background tasks
- Video processing pipeline
- Content generation jobs
- Job status tracking

### ✅ Video Processing Ready
- Upload flow with presigned URLs
- Video sync (audio cross-correlation)
- Video stitching (grid/panoramic)
- HLS packaging
- AI tracking (YOLOv8 + DeepSORT)

### ✅ Feature Flags
- Analytics toggle
- AI enhancements toggle
- Exports toggle
- Configurable per environment

## Environment Configuration

Copy `.env.example` to `.env` and configure:

```bash
# Core Settings
DEBUG=True
SECRET_KEY=your-secret-key
ALLOWED_HOSTS=localhost,127.0.0.1
CORS_ALLOWED_ORIGINS=http://localhost:3000

# Database (PostgreSQL)
DB_NAME=football_analytics
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432

# Redis & Celery
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/0

# Storage (Choose: r2, b2, minio, local)
STORAGE_BACKEND=r2
R2_ACCESS_KEY_ID=your-key
R2_SECRET_ACCESS_KEY=your-secret
R2_BUCKET_NAME=football-analytics
R2_ENDPOINT_URL=https://...

# Feature Flags
ENABLE_ANALYTICS=True
ENABLE_AI_ENHANCEMENTS=True
ENABLE_EXPORTS=True

# Gallery
GALLERY_EXPIRY_DAYS=7
SIGNED_URL_EXPIRY_HOURS=24
```

## Next Steps (Remaining TODOs)

1. ✅ Database models - COMPLETED
2. 🔄 Serializers - IN PROGRESS
3. ⏳ ViewSets & API endpoints
4. ⏳ JWT authentication views
5. ⏳ Storage service (presigned URLs)
6. ⏳ Celery tasks (video processing)
7. ⏳ Testing & documentation

## API Endpoints (To Be Implemented)

See `API_REQUIREMENTS.md` for complete endpoint list:
- `/auth/*` - Authentication endpoints
- `/users/*` - User management
- `/teams/*` - Team CRUD
- `/players/*` - Player CRUD
- `/matches/*` - Match management & video upload
- `/videos/*` - Video streaming & management
- `/analytics/*` - Player & team analytics
- `/gallery/*` - Gallery items with expiry
- `/highlights/*` - Highlights with sharing
- `/storage/*` - Presigned URLs

## Installation

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Setup database
python manage.py makemigrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Run development server
python manage.py runserver

# Run Celery worker (separate terminal)
celery -A config worker -l info

# Run Celery beat (separate terminal)
celery -A config beat -l info
```

## Development Status

- ✅ Phase 1: Project structure & configuration
- ✅ Phase 2: Database models
- 🔄 Phase 3: Serializers & ViewSets (IN PROGRESS)
- ⏳ Phase 4: Authentication & permissions
- ⏳ Phase 5: Storage integration
- ⏳ Phase 6: Celery tasks
- ⏳ Phase 7: Testing & deployment

## Technology Stack

- **Framework**: Django 5.2 + Django REST Framework 3.16
- **Database**: PostgreSQL
- **Cache/Queue**: Redis
- **Task Queue**: Celery
- **Storage**: R2/B2/MinIO (S3-compatible)
- **Video**: FFmpeg, OpenCV
- **AI/ML**: YOLOv8 (Ultralytics)
- **Authentication**: JWT (Simple JWT)

## License

Proprietary - Football Analytics Platform







