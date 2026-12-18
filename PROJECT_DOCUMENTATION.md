# Mentora AI — Project Documentation

## 1. Overview

Mentora AI is a full-stack personalized learning and career-preparation platform. It combines academic planning, AI tutoring, study resources, coding-platform tracking, resume and career guidance, and placement preparation in one application.

The repository is organized as a React frontend and a FastAPI backend. Docker Compose can run the frontend, backend, and a PostgreSQL database with pgvector support.

## 2. Technology Stack

### Frontend

- React 18
- TypeScript
- Vite
- React Router
- Tailwind CSS
- Axios
- Recharts
- Lucide React
- React Hook Form and Zod
- Vitest

### Backend

- Python
- FastAPI
- SQLAlchemy 2
- Alembic
- Pydantic and Pydantic Settings
- PostgreSQL/SQLite support
- JWT authentication
- Passlib and python-jose
- pytest and httpx

### External Integrations

- LeetCode public GraphQL data
- Codeforces API
- GitHub OAuth and API data
- Groq-powered AI analysis
- PostgreSQL pgvector for vector-related database support

## 3. Repository Structure

```text
MentoraAi/
├── frontend/                  React and TypeScript application
│   ├── src/
│   │   ├── App.tsx            Route definitions
│   │   ├── main.tsx           React application entry point
│   │   ├── components/        Shared UI and coding workspace components
│   │   ├── context/           Authentication context
│   │   ├── pages/             Route-level pages
│   │   └── services/          Axios and external API clients
│   ├── Dockerfile
│   ├── package.json
│   ├── vite.config.ts
│   └── tailwind.config.js
├── backend/
│   ├── app/
│   │   ├── api/v1/            REST API route modules
│   │   ├── core/              Configuration and security
│   │   ├── db/                Database engine and session setup
│   │   ├── models/            SQLAlchemy database models
│   │   ├── schemas/           Pydantic request/response models
│   │   └── services/          Platform, roadmap, and AI services
│   ├── alembic/               Database migrations
│   ├── tests and utility scripts
│   ├── requirements.txt
│   └── Dockerfile
├── docker-compose.yml
├── DATABASE_SETUP.sql
├── run-backend.py
├── start-backend.bat
├── README.md
└── project status and setup documentation
```

## 4. Frontend

### Application Entry and Routing

The frontend entry point initializes React and wraps the application with the authentication provider.

The main routes are:

| Route | Page | Access |
|---|---|---|
| `/` | Landing page | Public |
| `/signup` | Enhanced sign-up flow | Public |
| `/signin` | Sign-in page | Public |
| `/onboarding` | Student onboarding | Authenticated |
| `/dashboard` | Main dashboard | Authenticated |
| `/tutor` | AI tutor | Authenticated |
| `/study-hub` | Study resources | Authenticated |
| `/academics` | Academic intelligence | Authenticated |
| `/planner` | Study planner | Authenticated |
| `/coding` | Coding workspace | Authenticated |
| `/career` | Career hub | Authenticated |
| `/profile` | Student profile | Authenticated |
| `/settings` | Application settings | Authenticated |

Authentication is managed through `AuthContext.tsx`. It stores the JWT and user data in browser local storage and applies the token to frontend API clients.

### Frontend Pages

- `Landing.tsx` — product introduction and entry to sign-up or sign-in.
- `SignUp.tsx` and `SignUpEnhanced.tsx` — account registration interfaces.
- `SignIn.tsx` — user authentication interface.
- `Onboarding.tsx` — collects or updates initial student information.
- `Dashboard.tsx` — central overview for the student's learning activity.
- `AITutor.tsx` — AI tutor and doubt-solving interface.
- `StudyHub.tsx` — study resources, learning materials, and related tools.
- `AcademicIntelligence.tsx` — attendance, marks, assessments, and academic analytics.
- `StudyPlanner.tsx` — study scheduling and planning interface.
- `CodingWorkspace.tsx` — coding profiles, analytics, roadmap, and platform connections.
- `CodingWorkspaceNew.tsx` — alternate or newer coding workspace implementation.
- `CareerHub.tsx` — certificates, interviews, resumes, recommendations, and placement readiness.
- `Profile.tsx` — profile and student information.
- `Settings.tsx` — application settings.

### Coding Workspace Components

The coding workspace is divided into reusable components:

- LeetCode, Codeforces, and GitHub connection components
- Overview, analysis, and analytics tabs
- Activity history
- Activity creation dialog
- Career recommendations
- Coding topic cards
- Roadmap problem list
- Shared application layout

### Frontend API Services

- `api.ts` communicates with general authentication and profile endpoints.
- `codingApi.ts` handles coding platforms, topics, roadmap, and analytics.
- `leetcodeApi.ts` fetches and processes LeetCode public profile data in the browser and provides local roadmap and topic-gap helpers.

## 5. Backend

### Application Startup

`backend/app/main.py` creates the FastAPI application, enables CORS, creates the upload directory, serves uploaded files at `/uploads`, registers API routes, and exposes:

- `GET /` — API status message
- `GET /health` — health check
- Swagger documentation at `/docs`
- ReDoc documentation at `/redoc`

The API prefix is `/api/v1`.

### API Route Groups

#### Authentication

Base route: `/api/v1/auth`

- `POST /signup`
- `POST /signin`
- `GET /me`

The authentication flow creates a user and student profile, can generate an initial coding roadmap based on the selected dream role, and returns a JWT access token.

#### Profile

Base route: `/api/v1/profile`

- `GET /`
- `PUT /`
- `POST /onboarding/complete`
- `POST /generate-roadmap`

#### Coding

Base route: `/api/v1/coding`

- Coding activity create, list, and delete operations
- Codeforces connect, profile, sync, and disconnect operations
- GitHub authorization, profile, and disconnect operations
- Problem topic and topic-detail endpoints
- Coding roadmap generation and progress updates
- Coding analytics overview, topic distribution, and activity charts

#### Career

Base route: `/api/v1/career`

- Certificate management
- Interview records
- Career recommendation records and status updates
- Resume analysis
- Skill-gap analysis
- Placement-readiness score

#### LeetCode

Base route: `/api/v1/leetcode`

- Authenticated profile connection and synchronization
- Test and demo profile endpoints
- Profile analysis and disconnect operations
- Career recommendations
- Interview preparation plan
- Personalized study plan
- Strength and weakness analysis
- Groq AI analysis endpoints

## 6. Database Models

The SQLAlchemy models cover:

### Users and Profiles

- `User`
- `StudentProfile`

### Academic and Subject Data

- `Subject`
- `Topic`
- `Attendance`
- `Assessment`
- `Assignment`
- `Exam`
- `StudyPlan`
- `StudySession`

### Learning and Tutoring

- `TutorConversation`
- `TutorMessage`
- `LearningEvent`
- `TopicMastery`
- `MistakeRecord`
- `LearningResource`
- `DocumentChunk`
- `Flashcard`
- `FlashcardProgress`
- `Quiz`
- `QuizQuestion`
- `QuizAttempt`
- `Notification`

### Coding and Competitive Programming

- `CodingActivity`
- `Skill`
- `CodeforcesProfile`
- `CodeforcesSubmission`
- `CodeforcesContestParticipation`
- `GitHubProfile`
- `GitHubRepository`
- `GitHubContribution`
- `ProblemTopic`
- `TopicPerformance`
- `CodingRoadmap`
- `RoadmapPhase`
- `RoadmapProgress`

### Career

- `Certificate`
- `Interview`
- `CareerRecommendation`
- `Resume`
- `ResumeAnalysis`

## 7. Backend Services

- `ai_agent_service.py` — general AI agent integration.
- `groq_analysis_service.py` — Groq-based LeetCode profile and career analysis.
- `leetcode_service.py` — LeetCode API and profile processing.
- `codeforces_service.py` — Codeforces profile and submission integration.
- `github_service.py` — GitHub OAuth and repository/profile integration.
- `roadmap_service.py` — coding roadmap generation and management.
- `career_agent_coding.py` — coding and career recommendation logic.

## 8. Configuration

The backend reads environment values through Pydantic Settings. Important settings include:

- `DATABASE_URL`
- `SECRET_KEY`
- `ALGORITHM`
- `ACCESS_TOKEN_EXPIRE_MINUTES`
- `AI_PROVIDER`
- `OPENAI_API_KEY`
- `ANTHROPIC_API_KEY`
- `EMBEDDING_MODEL`
- `EMBEDDING_DIMENSION`
- `UPLOAD_DIR`
- `MAX_UPLOAD_SIZE_MB`
- `GITHUB_API_TOKEN`
- `GITHUB_CLIENT_ID`
- `GITHUB_CLIENT_SECRET`
- `GITHUB_REDIRECT_URI`
- `FRONTEND_URL`
- `CORS_ORIGINS`

The frontend uses `VITE_API_URL`, with `http://localhost:8000` as the default.

The default backend settings use SQLite, while Docker Compose uses PostgreSQL with pgvector.

## 9. Docker Setup

Docker Compose defines three services:

| Service | Purpose | Port |
|---|---|---|
| `db` | PostgreSQL with pgvector | 5432 |
| `backend` | FastAPI application | 8000 |
| `frontend` | Vite development server | 5173 |

Start the application:

```powershell
docker-compose up -d
```

Stop the application:

```powershell
docker-compose down
```

The PostgreSQL data is stored in the `pgdata` Docker volume.

## 10. Local Development

### Backend

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Backend scripts are also provided for database setup and utilities:

- `init_db.py`
- `add_columns.py`
- `create_account.py`
- `check_schema.py`
- `verify_schema.py`
- `view_all_data.py`
- `view_database_simple.py`
- `check_roadmap.py`

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

Useful frontend scripts:

- `npm run dev` — development server
- `npm run build` — TypeScript compile and production build
- `npm run lint` — ESLint checks
- `npm run preview` — preview the production build
- `npm run test` — run Vitest

## 11. Database and Migration

Database setup is supported through SQLAlchemy and Alembic. The migration directory currently includes an initial migration.

Database utility scripts can inspect tables, add columns, seed accounts, and verify data. `DATABASE_SETUP.sql` contains direct PostgreSQL setup instructions or SQL.

The backend can run with SQLite through `DATABASE_URL=sqlite:///./mentora.db`; Docker Compose configures PostgreSQL by default.

## 12. Tests

Backend test files cover authentication, sign-up and sign-in flows, LeetCode data access, Groq endpoints, analysis behavior, and database/auth checks.

Frontend tests can be run through the Vitest configuration in `package.json`.

Representative backend test files:

- `test_auth.py`
- `test_signup.py`
- `test_signup_flow.py`
- `test_signin.py`
- `test_analysis.py`
- `test_groq_endpoints.py`
- `test_leetcode_direct.py`

## 13. Included Setup and Status Documentation

The repository contains several implementation guides and status notes:

- `START_HERE.md` and phase-specific `START_HERE_PHASE_*.txt` — implementation and startup notes.
- `QUICK_START_TESTING.txt` — quick testing instructions.
- `ENHANCED_SIGNUP_SYSTEM.md` — enhanced sign-up implementation.
- `SIGNUP_QUICKSTART.md` — sign-up setup and usage.
- `CONNECT_LEETCODE_GUIDE.md` and `LEETCODE_DATA_FLOW.md` — LeetCode integration guidance.
- `GROQ_INTEGRATION_GUIDE.md` and `GROQ_QUICK_START.md` — Groq setup.
- `ANALYSIS_TAB_*.md`, `REAL_ANALYSIS_ENABLED.md`, and `SUCCESS_ANALYSIS_TAB_WORKING.md` — coding analysis implementation and fixes.
- `CREDENTIALS_ERROR_FIX.md` — credentials troubleshooting.
- `FIXES_APPLIED.md` — fixes recorded during development.
- `SYSTEM_STATUS.md`, `SYSTEM_READY_FOR_TESTING.md`, and `STATUS.txt` — system readiness and status notes.
- `PHASE_1_FINAL_SUMMARY.txt`, `PHASE_2_FINAL_SUMMARY.txt`, `PHASE_3B_SUMMARY.txt`, and `MODULE_4_IMPLEMENTATION_SUMMARY.txt` — implementation summaries.

These files are primarily development notes and may describe intermediate states, demo fallbacks, or fixes that should be checked against the current source code.
