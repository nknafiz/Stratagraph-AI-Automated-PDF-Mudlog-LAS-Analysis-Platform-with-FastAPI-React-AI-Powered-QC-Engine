# Stratagraph — Automated QC Platform

A production-grade automated quality-control platform for oilfield document validation. The system ingests multi-format uploads (Daily Report PDFs, 1-inch / 5-inch Mudlog PDFs, LAS files), runs a domain-aware cross-file comparison engine, produces a weighted QC score with structured deficiency output, and exposes a role-based supervisor dashboard with override workflow and audit trail.

## Tech Stack

- **Backend**: FastAPI (async), SQLModel, PostgreSQL, Supabase, Docker
- **Frontend**: React 18, Vite, Styled Components
- **QC Engine**: Python 3.11, pdfplumber, PyMuPDF, lasio
- **Background Jobs**: Celery + Redis
- **Database Migrations**: Alembic

## Features

- **Multi-format file ingestion**: Daily Reports, Mudlogs (1in/5in), LAS files
- **12 domain-aware QC checks** with weighted scoring:
  - Well info consistency (critical, w:10)
  - Depth range alignment (critical, w:9)
  - Date consistency (critical, w:8)
  - Total gas reconciliation (major, w:8)
  - LAS required curves (major, w:7)
  - Drilling param anomaly (major, w:7)
  - LAS null value check (major, w:6)
  - LAS flatline detection (major, w:6)
  - Header/footer completeness (minor, w:6)
  - Section completeness (minor, w:5)
  - LAS unit consistency (minor, w:5)
  - Mnemonic alias check (minor, w:4)
- **Weighted scoring**: PASS ≥85, REVIEW ≥60, FAIL <60
- **Role-based access control**: Crew and Supervisor roles
- **Supervisor override workflow** with full audit trail
- **PDF/JSON export** of QC reports
- **Analytics dashboard** for supervisors

## Project Structure

```
pdf-analysis/
├── backend/
│   ├── src/
│   │   ├── auth/              # JWT auth, RBAC, user management
│   │   ├── upload/            # Multi-file ingest + Supabase storage
│   │   ├── qc_engine/         # Core domain — parsing + validation
│   │   │   ├── checks/        # 12 QC check implementations
│   │   │   ├── pdf_extractor.py
│   │   │   ├── las_parser.py
│   │   │   └── orchestrator.py
│   │   ├── reports/           # Report lifecycle + PDF/JSON export
│   │   ├── overrides/         # Supervisor check override + audit trail
│   │   ├── analytics/         # Supervisor dashboard aggregates
│   │   ├── core/              # Shared infrastructure
│   │   └── main.py            # App factory
│   ├── alembic/               # DB migrations
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                  # React 18 + Vite + Styled Components
├── docker-compose.yml
├── .env.example
└── README.md
```

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Redis 7+
- Docker & Docker Compose (optional)

### Local Development Setup

1. **Clone the repository**
```bash
git clone <repository-url>
cd pdf-analysis
```

2. **Set up environment variables**
```bash
cp .env.example .env
# Edit .env with your configuration
```

3. **Start services with Docker Compose**
```bash
docker-compose up -d
```

This will start:
- PostgreSQL on port 5432
- Redis on port 6379
- Backend API on port 8000
- Frontend on port 5173

4. **Run database migrations**
```bash
cd backend
alembic upgrade head
```

5. **Access the application**
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Manual Backend Setup (without Docker)

1. **Create virtual environment**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Set up database**
```bash
# Create PostgreSQL database
createdb stratagraph

# Run migrations
alembic upgrade head
```

4. **Run the server**
```bash
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

### Manual Frontend Setup (without Docker)

1. **Install dependencies**
```bash
cd frontend
npm install
```

2. **Start development server**
```bash
npm run dev
```

## API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Create user account
- `POST /api/v1/auth/login` - Login (returns JWT token)
- `GET /api/v1/auth/me` - Get current user

### Reports
- `POST /api/v1/reports` - Create report job
- `GET /api/v1/reports` - List reports (crew: own, supervisor: all)
- `GET /api/v1/reports/{id}` - Get full report
- `DELETE /api/v1/reports/{id}` - Soft delete

### Upload & QC
- `POST /api/v1/reports/{id}/upload` - Upload file
- `POST /api/v1/reports/{id}/run` - Trigger QC engine
- `GET /api/v1/reports/{id}/status` - Poll QC status

### Overrides (supervisor only)
- `PATCH /api/v1/checks/{id}/override` - Override check result
- `GET /api/v1/reports/{id}/audit` - Get override audit trail

### Export & Analytics
- `GET /api/v1/reports/{id}/export/json` - Export as JSON
- `GET /api/v1/reports/{id}/export/pdf` - Export as PDF
- `GET /api/v1/analytics/summary` - Analytics summary
- `GET /api/v1/analytics/trends` - Score trends
- `GET /api/v1/analytics/checks` - Fail rate by check

## QC Score Calculation

Score formula: `Σ(weight × pass_flag) / Σ(weights) × 100`

- **PASS**: Score ≥85
- **REVIEW**: Score ≥60 and <85
- **FAIL**: Score <60

## Testing

### Backend Tests
```bash
cd backend
pytest tests/
```

### Frontend Tests
```bash
cd frontend
npm test
```

## Deployment

### Production Deployment

1. **Set production environment variables**
```bash
export SECRET_KEY=$(openssl rand -hex 32)
export DATABASE_URL=<production-database-url>
export SUPABASE_URL=<supabase-url>
export SUPABASE_KEY=<supabase-key>
```

2. **Build and deploy with Docker**
```bash
docker-compose -f docker-compose.yml up -d --build
```

3. **Run migrations**
```bash
docker-compose exec backend alembic upgrade head
```

## Security Notes

- JWT tokens expire after 24 hours
- File type validation uses magic bytes (not just extensions)
- Supabase signed URLs (never public)
- CORS restricted to frontend origin
- Rate limiting on upload + run endpoints
- Input sanitization on all string fields

## Engineering Standards

- All QC checks implement abstract `CheckRunner` interface
- Per-check error isolation (one failure never aborts the run)
- Structlog request-ID tracing
- Alembic migration history
- Async session management with proper teardown
- LAS null = -9999.25 handled explicitly
- Mnemonic alias registry before validation
- Depth reference mismatch (KB vs RKB) flagged
- Gas component order canonical (C1→C2→C3→iC4→nC4→iC5→nC5)

## License

Proprietary - All rights reserved

## Support

For technical support, contact the development team.
