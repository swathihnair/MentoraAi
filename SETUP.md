# Mentora AI - Complete Setup Guide

## Prerequisites

Before you begin, ensure you have the following installed:

- **Node.js** 18+ and npm
- **Python** 3.11+
- **PostgreSQL** 15+ with pgvector extension
- **Docker & Docker Compose** (optional, recommended)
- **Git**

## Environment Setup

### 1. Clone and Configure

```bash
# Clone the repository
git clone <repository-url>
cd mentora-ai

# Copy environment file
copy .env.example .env

# Edit .env with your actual values
```

### 2. Configure Environment Variables

Edit `.env` file with your credentials:

```env
# Database
DATABASE_URL=postgresql://mentora:mentora_password@localhost:5432/mentora_db

# Backend
SECRET_KEY=your-strong-secret-key-here-change-this
ACCESS_TOKEN_EXPIRE_MINUTES=10080

# AI Provider (choose one)
AI_PROVIDER=openai
OPENAI_API_KEY=sk-your-openai-api-key
# OR
# AI_PROVIDER=anthropic
# ANTHROPIC_API_KEY=your-anthropic-api-key

# File Upload
UPLOAD_DIR=./uploads
MAX_UPLOAD_SIZE_MB=50
```

## Option 1: Docker Setup (Recommended)

### Start All Services

```cmd
docker-compose up -d
```

This will start:
- PostgreSQL with pgvector on port 5432
- Backend API on port 8000
- Frontend on port 5173

### View Logs

```cmd
docker-compose logs -f
```

### Stop Services

```cmd
docker-compose down
```

## Option 2: Manual Setup

### Backend Setup

```cmd
cd backend

REM Create virtual environment
python -m venv venv
venv\Scripts\activate

REM Install dependencies
pip install -r requirements.txt

REM Run database migrations
alembic upgrade head

REM Start the backend server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Database Setup (PostgreSQL)

```cmd
REM Install PostgreSQL and pgvector extension
REM Then create the database

psql -U postgres
CREATE DATABASE mentora_db;
CREATE USER mentora WITH PASSWORD 'mentora_password';
GRANT ALL PRIVILEGES ON DATABASE mentora_db TO mentora;
\c mentora_db
CREATE EXTENSION vector;
\q
```

### Frontend Setup

```cmd
cd frontend

REM Install dependencies
npm install

REM Start development server
npm run dev
```

## Database Migrations

### Create New Migration

```cmd
cd backend
alembic revision --autogenerate -m "Description of changes"
```

### Apply Migrations

```cmd
alembic upgrade head
```

### Rollback Migration

```cmd
alembic downgrade -1
```

## Running Tests

### Backend Tests

```cmd
cd backend
pytest
```

### Frontend Tests

```cmd
cd frontend
npm test
```

## Accessing the Application

After setup is complete:

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Default Test Account

After running the application, create an account through the signup page.

## Troubleshooting

### Port Already in Use

**Frontend (5173):**
```cmd
netstat -ano | findstr :5173
taskkill /PID <process_id> /F
```

**Backend (8000):**
```cmd
netstat -ano | findstr :8000
taskkill /PID <process_id> /F
```

### Database Connection Issues

1. Ensure PostgreSQL is running
2. Verify credentials in `.env`
3. Check if `mentora_db` database exists
4. Ensure pgvector extension is installed

### Migration Errors

```cmd
cd backend
REM Reset database (WARNING: This deletes all data)
alembic downgrade base
alembic upgrade head
```

### Module Import Errors

```cmd
cd backend
pip install -r requirements.txt --upgrade
```

### Frontend Build Errors

```cmd
cd frontend
REM Clear cache and reinstall
rmdir /s /q node_modules
rmdir /s /q dist
npm install
```

## Development Workflow

### 1. Start Development Environment

```cmd
REM Terminal 1 - Backend
cd backend
venv\Scripts\activate
uvicorn app.main:app --reload

REM Terminal 2 - Frontend
cd frontend
npm run dev
```

### 2. Make Changes

- Backend code changes trigger automatic reload
- Frontend changes trigger hot module replacement

### 3. Run Tests Before Committing

```cmd
REM Backend
cd backend
pytest

REM Frontend
cd frontend
npm test
```

## Production Deployment

### Build Frontend

```cmd
cd frontend
npm run build
```

The production build will be in `frontend/dist/`

### Run Backend in Production

```cmd
cd backend
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Environment Variables for Production

Ensure these are set properly:

```env
DEBUG=False
SECRET_KEY=<strong-random-key>
DATABASE_URL=<production-database-url>
CORS_ORIGINS=https://your-domain.com
```

## Project Structure Reference

```
mentora-ai/
├── backend/
│   ├── alembic/              # Database migrations
│   ├── app/
│   │   ├── api/v1/           # API routes
│   │   ├── core/             # Config & security
│   │   ├── db/               # Database setup
│   │   ├── models/           # SQLAlchemy models
│   │   ├── schemas/          # Pydantic schemas
│   │   └── main.py           # FastAPI app
│   ├── tests/                # Backend tests
│   └── requirements.txt      # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── pages/            # Page components
│   │   ├── context/          # React context
│   │   ├── services/         # API services
│   │   └── main.tsx          # Entry point
│   └── package.json          # Node dependencies
├── docker-compose.yml        # Docker services
├── .env.example              # Environment template
└── README.md                 # Project documentation
```

## Next Steps

1. Complete AI agent implementation for tutoring module
2. Implement document processing pipeline for Study Hub
3. Build academic tracking and planning features
4. Add coding practice and career modules
5. Implement RAG (Retrieval-Augmented Generation)
6. Add real-time notifications
7. Implement shared learning memory across modules

## Support

For issues and questions:
1. Check this documentation
2. Review error logs
3. Check API documentation at http://localhost:8000/docs
4. Review the codebase README.md

## License

Proprietary - All rights reserved
