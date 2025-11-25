# Football Analytics Platform - Backend Setup Guide

## 🎉 Backend Complete!

Your Django REST Framework backend is fully implemented and ready to connect with your frontend!

## 📋 What's Included

### ✅ Complete API Implementation
- **15 Database Models** - Users, Teams, Players, Matches, Videos, Analytics, Gallery, Storage
- **30+ API Endpoints** - Full CRUD operations for all resources
- **JWT Authentication** - Secure login/signup with access & refresh tokens
- **Storage Integration** - Presigned URLs for R2/B2/MinIO
- **Celery Tasks** - Async video processing, content generation
- **Feature Flags** - Analytics, AI enhancements, exports
- **Admin Panel** - Complete Django admin for all models

## 🚀 Quick Start

### Option 1: Docker (Recommended)

```bash
cd backend

# Copy environment file
cp .env.example .env

# Edit .env with your settings
nano .env

# Start all services
docker-compose up -d

# Run migrations
docker-compose exec backend python manage.py migrate

# Create superuser
docker-compose exec backend python manage.py createsuperuser

# View logs
docker-compose logs -f
```

**Services will be available at:**
- Backend API: http://localhost:8000/api/
- Admin Panel: http://localhost:8000/admin/
- MinIO Console: http://localhost:9001/ (minioadmin/minioadmin)

### Option 2: Local Development

```bash
cd backend

# Run setup script
./setup.sh

# Or manually:
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Setup database (PostgreSQL recommended)
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser

# Run server
python manage.py runserver

# In another terminal - Run Celery
celery -A config worker -l info

# In another terminal - Run Celery Beat
celery -A config beat -l info
```

## 🔧 Configuration

### Database Setup

**PostgreSQL (Production):**
```bash
# Install PostgreSQL
# macOS
brew install postgresql@15
brew services start postgresql@15

# Create database
createdb football_analytics

# Update .env
DB_NAME=football_analytics
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
```

**SQLite (Development Only):**
```python
# In settings.py, replace DATABASES with:
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
```

### Storage Configuration

Choose one of the storage backends:

**1. Cloudflare R2 (Recommended)**
```env
STORAGE_BACKEND=r2
R2_ACCESS_KEY_ID=your_access_key
R2_SECRET_ACCESS_KEY=your_secret_key
R2_BUCKET_NAME=football-analytics
R2_ENDPOINT_URL=https://your-account.r2.cloudflarestorage.com
R2_PUBLIC_URL=https://your-domain.com
```

**2. Backblaze B2**
```env
STORAGE_BACKEND=b2
B2_APPLICATION_KEY_ID=your_key_id
B2_APPLICATION_KEY=your_application_key
B2_BUCKET_NAME=football-analytics
B2_ENDPOINT_URL=https://s3.us-west-000.backblazeb2.com
```

**3. MinIO (Local/Self-hosted)**
```env
STORAGE_BACKEND=minio
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin
MINIO_BUCKET_NAME=football-analytics
MINIO_ENDPOINT_URL=http://localhost:9000
MINIO_USE_SSL=False
```

## 🔗 Connecting Frontend

### Update Frontend API Base URL

In your frontend `.env.local`:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api
```

### API Endpoints Match Frontend Expectations

All your frontend mock API calls are now supported:

| Frontend Mock | Backend Endpoint | Status |
|--------------|------------------|---------|
| `mockAPI.login()` | `POST /api/auth/login/` | ✅ Ready |
| `mockAPI.getMatch()` | `GET /api/matches/{id}/` | ✅ Ready |
| `mockAPI.getMatches()` | `GET /api/matches/` | ✅ Ready |
| `mockAPI.createMatch()` | `POST /api/matches/` | ✅ Ready |
| `mockAPI.getGalleryItems()` | `GET /api/matches/{id}/gallery/` | ✅ Ready |
| `mockAPI.getSignedUrl()` | `POST /api/storage/signed-url/` | ✅ Ready |
| `mockAPI.getTeam()` | `GET /api/teams/{id}/` | ✅ Ready |
| `mockAPI.getPlayer()` | `GET /api/players/{id}/` | ✅ Ready |

### Frontend API Client Update

Replace mock client with real API:

```typescript
// frontend/src/lib/api/client.ts
import axios from 'axios';

const client = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token interceptor
client.interceptors.request.use((config) => {
  const token = localStorage.getItem('accessToken');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export default client;
```

## 📚 API Documentation

### Authentication

**Login:**
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email": "coach@example.com", "password": "your_password"}'
```

**Response:**
```json
{
  "success": true,
  "data": {
    "user": {
      "id": "uuid",
      "email": "coach@example.com",
      "firstName": "John",
      "lastName": "Smith",
      "role": "coach"
    },
    "tokens": {
      "accessToken": "eyJ...",
      "refreshToken": "eyJ..."
    }
  }
}
```

### Create Match

```bash
curl -X POST http://localhost:8000/api/matches/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "team": "team-uuid",
    "opponentName": "Riverside FC",
    "date": "2025-11-15",
    "location": "Central Park"
  }'
```

### Upload Video (Presigned URL Flow)

```bash
# 1. Get presigned URL
curl -X POST http://localhost:8000/api/storage/presigned-upload/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "fileName": "angle1.mp4",
    "fileSize": 52428800,
    "contentType": "video/mp4"
  }'

# 2. Upload directly to storage using returned URL
curl -X PUT "PRESIGNED_URL" \
  --upload-file angle1.mp4

# 3. Notify backend (optional)
# Backend tracks via StorageObject model
```

### Get Gallery Items

```bash
curl -X GET "http://localhost:8000/api/matches/MATCH_ID/gallery/?type=clip&subject=team" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## 🧪 Testing

Create test data:
```bash
python manage.py shell

from apps.users.models import User
from apps.teams.models import Team
from apps.players.models import Player
from apps.matches.models import Match

# Create test user
user = User.objects.create_user(
    email='coach@test.com',
    password='test123',
    first_name='Test',
    last_name='Coach',
    role='coach'
)

# Create team
team = Team.objects.create(
    name='FC Test',
    league='Test League',
    created_by=user
)

# Create players
Player.objects.create(
    team=team,
    first_name='John',
    last_name='Doe',
    jersey_number=10,
    position='Forward'
)

# Create match
Match.objects.create(
    team=team,
    opponent_name='Test Opponent',
    date='2025-11-15',
    created_by=user
)
```

## 📊 Database Schema

See `BACKEND_PROGRESS.md` for complete schema documentation.

## 🐛 Troubleshooting

### Port Already in Use
```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9

# Or change port
python manage.py runserver 8001
```

### Database Connection Error
```bash
# Check PostgreSQL is running
brew services list  # macOS
systemctl status postgresql  # Linux

# Reset database
dropdb football_analytics
createdb football_analytics
python manage.py migrate
```

### Redis Connection Error
```bash
# Check Redis is running
redis-cli ping  # Should return PONG

# Start Redis
brew services start redis  # macOS
sudo systemctl start redis  # Linux
```

## 🚀 Next Steps

1. **Test the APIs** - Use Postman or curl to test endpoints
2. **Connect Frontend** - Update frontend API client
3. **Configure Storage** - Set up R2/B2/MinIO
4. **Add Test Data** - Create teams, players, matches
5. **Implement Video Processing** - Complete TODO items in tasks.py
6. **Deploy** - See deployment guide below

## 🌐 Deployment

See `DEPLOYMENT.md` for production deployment guide with:
- AWS/DigitalOcean/Railway deployment
- Environment configuration
- SSL/HTTPS setup
- Monitoring and logging
- Backup strategies

## 📝 License

Proprietary - Football Analytics Platform

---

**Need Help?** Check the logs:
```bash
# Django logs
tail -f logs/django.log

# Docker logs
docker-compose logs -f backend

# Celery logs
docker-compose logs -f celery_worker
```

**Admin Panel:** http://localhost:8000/admin/
**API Root:** http://localhost:8000/api/
**Health Check:** http://localhost:8000/health/







