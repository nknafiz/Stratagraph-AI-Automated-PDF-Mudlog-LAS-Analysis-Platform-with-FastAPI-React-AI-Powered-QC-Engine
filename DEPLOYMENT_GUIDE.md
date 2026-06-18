# Stratagraph QC Platform - Deployment Guide

## Summary of Changes Made

### Database Configuration Updates
- **Backend Config** (`backend/src/core/config.py`): Updated default database URL to `postgresql+asyncpg://postgres:admin@localhost:5432/pdf_file`
- **Docker Compose** (`docker-compose.yml`): Updated PostgreSQL service credentials (postgres/admin/pdf_file) and updated backend/celery worker environment variables
- **Environment Example** (`.env.example`): Updated database URL to match new credentials

### Backend Fixes
- **Dependencies** (`backend/src/core/dependencies.py`): Fixed `get_current_user` function to properly fetch user from database instead of returning mock user
- **Routes** (`backend/src/overrides/routes.py`): Fixed incorrect audit endpoint path from `/api/v1/reports/{report_id}/audit` to `/reports/{report_id}/audit`

### Frontend Fixes
- **App Component** (`frontend/src/App.jsx`): Restored `AuthProvider` wrapper which is required for authentication context
- **Environment File** (`frontend/.env`): Created with `VITE_API_URL=http://localhost:8000`

### New Files Created
- **Admin Setup Script** (`backend/scripts/create_admin.py`): Script to create initial admin/superuser account
- **Scripts Package** (`backend/scripts/__init__.py`): Package initialization file

## New Environment Variables Required

### Backend (.env)
```bash
# Database (REQUIRED - updated to match your setup)
DATABASE_URL=postgresql+asyncpg://postgres:admin@localhost:5432/pdf_file

# Security (REQUIRED - generate a secure key)
SECRET_KEY=your-secret-key-change-in-production-use-openssl-rand-hex-32

# Supabase (OPTIONAL - for file storage)
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-supabase-anon-key
SUPABASE_BUCKET=qc-files

# CORS (REQUIRED - adjust for your frontend URL)
CORS_ORIGINS=http://localhost:5173,http://localhost:3000

# Admin Account (for setup script)
ADMIN_EMAIL=admin@stratagraph.com
ADMIN_PASSWORD=admin123
```

### Frontend (.env)
```bash
VITE_API_URL=http://localhost:8000
```

## Commands to Start the Application

### Option 1: Using Docker Compose (Recommended)

1. **Start all services**:
```bash
docker-compose up -d
```

2. **Run database migrations**:
```bash
docker-compose exec backend alembic upgrade head
```

3. **Create admin user**:
```bash
docker-compose exec backend python scripts/create_admin.py
```

4. **View logs**:
```bash
docker-compose logs -f
```

5. **Stop services**:
```bash
docker-compose down
```

### Option 2: Manual Setup (Development)

#### Backend Setup

1. **Create virtual environment**:
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
```

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Set up environment variables**:
```bash
cp ../.env.example .env
# Edit .env with your configuration
```

4. **Create database**:
```bash
createdb pdf_file
```

5. **Run migrations**:
```bash
alembic upgrade head
```

6. **Create admin user**:
```bash
python scripts/create_admin.py
```

7. **Start backend server**:
```bash
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend Setup

1. **Install dependencies**:
```bash
cd frontend
npm install
```

2. **Start development server**:
```bash
npm run dev
```

## Steps to Test Full Login and PDF Upload Workflow

### 1. Initial Setup

1. **Start PostgreSQL database** (if not using Docker):
```bash
# Ensure PostgreSQL is running with user: postgres, password: admin, database: pdf_file
```

2. **Run database migrations**:
```bash
cd backend
alembic upgrade head
```

3. **Create admin account**:
```bash
python scripts/create_admin.py
# Or set environment variables:
# ADMIN_EMAIL=admin@stratagraph.com
# ADMIN_PASSWORD=admin123
```

### 2. Start Services

1. **Start backend**:
```bash
cd backend
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

2. **Start frontend** (in separate terminal):
```bash
cd frontend
npm run dev
```

### 3. Test Authentication

1. **Open browser**: Navigate to `http://localhost:5173`

2. **Login with admin credentials**:
   - Email: `admin@stratagraph.com`
   - Password: `admin123`

3. **Verify dashboard access**: You should see the dashboard with your email displayed

### 4. Test Report Creation

1. **Click "New Report"** button on dashboard

2. **Enter job name**: e.g., "Well-12345-QC"

3. **Click "Create Report"**

4. **Upload files**:
   - Click "Browse files" or drag and drop
   - Supported formats: Daily Reports (PDF), Mudlogs (PDF), LAS files
   - Upload at least one file

5. **Click "Upload Files"**

6. **Click "Run QC"** to start quality checks

### 5. Test QC Processing

1. **Monitor progress**: The system will show QC processing status

2. **View results**: Once complete, navigate to the report detail page

3. **Check score**: Verify the QC score and verdict (PASS/REVIEW/FAIL)

4. **Review checks**: Examine individual check results

### 6. Test Supervisor Features (if logged in as supervisor)

1. **Access Analytics**: Click "Analytics" button in header
2. **View trends**: Check score trends and fail rates
3. **Override checks**: On report detail page, click override button for any failed check
4. **Add comment**: Enter override comment and confirm
5. **Verify audit**: Check that override appears in audit trail

### 7. Test Export Functionality

1. **JSON Export**: Click "Export JSON" button on report detail page
2. **PDF Export**: Click "Export PDF" button on report detail page
3. **Verify downloads**: Check that files download correctly

## Troubleshooting

### Database Connection Issues

**Error**: `connection to server at "localhost", port 5432 failed`

**Solution**:
- Ensure PostgreSQL is running
- Verify credentials: postgres/admin/pdf_file
- Check database exists: `psql -U postgres -l`

### Migration Issues

**Error**: `Target database is not up to date`

**Solution**:
```bash
alembic upgrade head
```

### Frontend API Connection Issues

**Error**: `Network Error` or `CORS error`

**Solution**:
- Verify backend is running on port 8000
- Check CORS_ORIGINS in backend .env
- Ensure VITE_API_URL in frontend .env is correct

### Authentication Issues

**Error**: `401 Unauthorized` or `Could not validate credentials`

**Solution**:
- Verify admin user was created successfully
- Check SECRET_KEY is set in backend .env
- Ensure token is being stored in localStorage

### File Upload Issues

**Error**: `File upload failed` or `Supabase error`

**Solution**:
- If using Supabase, verify SUPABASE_URL and SUPABASE_KEY
- Check file size is under 100MB limit
- Verify file type is supported (daily_report, mudlog_1in, mudlog_5in, las)

## Production Deployment Checklist

- [ ] Generate secure SECRET_KEY: `openssl rand -hex 32`
- [ ] Update database credentials for production
- [ ] Configure Supabase for file storage
- [ ] Set DEBUG=False in production
- [ ] Update CORS_ORIGINS to production frontend URL
- [ ] Configure SSL/TLS for HTTPS
- [ ] Set up proper logging and monitoring
- [ ] Configure backup strategy for database
- [ ] Set up rate limiting on API endpoints
- [ ] Review and update security headers
- [ ] Test all endpoints in production environment
- [ ] Change default admin password after first login

## API Endpoints Reference

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login and get token
- `GET /api/v1/auth/me` - Get current user
- `GET /api/v1/auth/users` - List users (supervisor only)

### Reports
- `POST /api/v1/reports` - Create new report
- `GET /api/v1/reports` - List reports
- `GET /api/v1/reports/{id}` - Get report details
- `DELETE /api/v1/reports/{id}` - Delete report
- `POST /api/v1/reports/{id}/upload` - Upload file to report
- `POST /api/v1/reports/{id}/run` - Run QC engine
- `GET /api/v1/reports/{id}/status` - Get QC status
- `GET /api/v1/reports/{id}/export/json` - Export as JSON
- `GET /api/v1/reports/{id}/export/pdf` - Export as PDF

### Overrides (Supervisor Only)
- `PATCH /api/v1/checks/{id}/override` - Override check result
- `GET /api/v1/checks/{id}/override` - Get override info
- `GET /api/v1/checks/reports/{id}/audit` - Get audit trail

### Analytics (Supervisor Only)
- `GET /api/v1/analytics/summary` - Get summary statistics
- `GET /api/v1/analytics/trends` - Get score trends
- `GET /api/v1/analytics/checks` - Get fail rates by check

## Support

For issues or questions, refer to the main README.md or contact the development team.
