# Mentora AI

**Your learning journey, drawn your way.**

Mentora AI is a personalized academic intelligence platform combining four intelligent subsystems:
- 📚 Personalized AI Tutor & Adaptive Learning Memory
- 🎓 Intelligent Study Hub & Learning Resources
- 📊 Academic Intelligence & Smart Planning
- 💻 Coding, Career & Placement Intelligence

## Design Philosophy

Mentora AI features a distinctive comic-book editorial design with:
- Warm off-white paper backgrounds with subtle grain
- Ink-black outlines and hand-drawn elements
- Comic panels, speech bubbles, and playful annotations
- Muted yet vibrant color palette (cobalt blue, tomato red, mustard yellow, teal)
- Thoughtful, human-crafted aesthetics

## Technology Stack

### Frontend
- React 18 with TypeScript
- Vite for build tooling
- Tailwind CSS for styling
- React Router for navigation
- Recharts for data visualization
- Lucide icons

### Backend
- Python 3.11+
- FastAPI for REST APIs
- SQLAlchemy + Alembic for database
- Pydantic for validation
- PostgreSQL with pgvector

### AI Services
- Provider-agnostic LLM integration
- RAG (Retrieval-Augmented Generation)
- Semantic search with embeddings
- Multi-agent orchestration

## Quick Start

### Prerequisites
- Node.js 18+ and npm/yarn
- Python 3.11+
- PostgreSQL 15+
- Docker and Docker Compose (optional)

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd mentora-ai
```

2. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

3. Start with Docker Compose (recommended):
```bash
docker-compose up -d
```

Or run services separately:

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

### Database Setup

```bash
cd backend
alembic upgrade head
```

### Running Tests

**Backend:**
```bash
cd backend
pytest
```

**Frontend:**
```bash
cd frontend
npm test
```

## Project Structure

```
mentora-ai/
├── frontend/
│   ├── src/
│   │   ├── components/     # Reusable components
│   │   ├── pages/          # Page components
│   │   ├── services/       # API clients
│   │   ├── hooks/          # Custom React hooks
│   │   ├── styles/         # Global styles
│   │   ├── types/          # TypeScript types
│   │   └── utils/          # Utilities
│   └── public/
├── backend/
│   ├── app/
│   │   ├── api/            # API routes
│   │   ├── models/         # SQLAlchemy models
│   │   ├── schemas/        # Pydantic schemas
│   │   ├── services/       # Business logic
│   │   ├── agents/         # AI agents
│   │   ├── core/           # Config & security
│   │   └── utils/          # Utilities
│   ├── alembic/            # Database migrations
│   └── tests/
└── docs/                   # Documentation & diagrams
```

## Environment Variables

See `.env.example` for required configuration:
- Database credentials
- JWT secret
- AI provider API keys
- File storage configuration

## Development Workflow

1. Create a feature branch
2. Implement changes with tests
3. Run linting and type checks
4. Ensure all tests pass
5. Submit pull request

## Features by Module

### Module 1: AI Tutor & Learning Memory
- ✅ Personalized doubt solving
- ✅ Syllabus-aware explanations
- ✅ Adaptive learning memory
- ✅ Weak topic identification
- ✅ Revision recommendations

### Module 2: Study Hub
- ✅ Notes management
- ✅ PDF/document processing
- ✅ AI summarization
- ✅ Flashcard generation
- ✅ Quiz generation
- ✅ Semantic search

### Module 3: Academic Intelligence
- ✅ Attendance tracking
- ✅ Marks management
- ✅ Study planner
- ✅ Performance analytics
- ✅ Exam preparation

### Module 4: Coding & Career
- ✅ Coding progress tracker
- ✅ Resume builder & analysis
- ✅ Interview preparation
- ✅ Skill gap analysis
- ✅ Placement readiness

## API Documentation

Once the backend is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## License

Proprietary - All rights reserved

## Support

For questions or issues, please contact the development team.
