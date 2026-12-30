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

On Windows, after installing the backend and frontend dependencies and configuring `backend/.env`, double-click `start-app.bat` to start both development servers and open the frontend.

1. Clone the repository:
```bash
git clone <repository-url>
cd mentora-ai
```

2. Set up environment variables:
```bash
cp .env.example backend/.env
# Edit backend/.env with your configuration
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
- ✅ Owner-scoped hybrid file search (ranked files and snippets; search does not generate an AI answer)

#### Study Hub Search: Architecture and Starter Implementation

**Deployment choice and scope:** This is a self-managed FastAPI/SQLAlchemy search path for personal Study Hub files, designed for up to roughly 1,000 files per user. Authorization is enforced by filtering completed resources by the authenticated owner before indexing or ranking. Results contain ranked files, snippets, highlights, facets, and typo corrections—not generated answers. ACL sharing and project-context ranking are not modeled by the current Study Hub schema.

**Data and indexing flow**

1. Uploads are parsed by the existing document processor. PDF, DOCX, PPTX, and supported images use their existing extractors; plain-text, JSON, markup, and code extensions use the text fallback. The resource stores title, type/extension, path, byte size, extracted content, subject/topic tags, and server-side modification time. Chunk section names are also treated as tags.
2. The upload SHA-256, modification time, access count, and last-access time are stored on `learning_resources`; chunks and their optional embeddings remain in `document_chunks`. Alembic migration `f2a7c91d4e63` adds those resource metadata columns.
3. The first search builds a per-user in-memory postings/BM25 index from owned completed resources and their chunks. A process-local cache signature tracks content hash and resource metadata; changed, reprocessed, newly uploaded, or deleted files trigger a rebuild for the affected user scope. The cache is lazy (built on first search), bounded to 64 scopes, and each server worker maintains its own cache. Reprocessing an unchanged file skips extraction and embedding work.
4. Queries support quoted phrases, implicit AND, OR/NOT, `filetype:`, `tag:`, `after:YYYY-MM-DD`, `before:YYYY-MM-DD`, prefix suggestions, and typo-tolerant fallback (parentheses are not supported). BM25 ranks content matches; filename, tag, path, and content hits add +10, +8, +5, and +2 respectively, with repeated content occurrences adding points. Lexical and semantic rankings are fused at weights 0.65/0.35 using Reciprocal Rank Fusion, followed by small recency and explicit-open frequency boosts. Snippets include character offsets for match highlighting.
5. Search, suggestion, and file-stream endpoints only read the authenticated user's resources. Search results can open the original file inline or download it as an attachment; opening records the access signal.

**Trade-offs and boundaries:** The lexical index is pure Python and process-local, so it avoids an external search service but is rebuilt independently by each worker and is not shared across instances. There is no filesystem watcher: uploaded-file hashes and reprocess requests are the synchronization mechanism. Semantic retrieval reuses stored chunk embeddings; when `OPENAI_API_KEY` is configured, the existing embedding provider sends embedding text to OpenAI, otherwise the app attempts its local sentence-transformers model. If neither is available, lexical search still works. A cross-encoder reranker is intentionally omitted to keep latency and deployment requirements low; project context and ACL-aware shared files require schema and product support before they can be ranked safely.

**Schema summary:** `learning_resources` holds `id`, `user_id`, `title`, `resource_type`, `file_path`, `file_size`, `content`, `subject`, `topic`, `content_hash`, `file_modified_at`, `access_count`, and `last_accessed_at`. `document_chunks` holds `resource_id`, `chunk_index`, `content`, `section`, `page_number`, and optional `embedding_json`. This keeps the initial implementation easy to run for a small personal corpus; larger multi-tenant deployments should replace the process-local cache with a shared lexical/vector service and add explicit shared-resource permission checks.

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
