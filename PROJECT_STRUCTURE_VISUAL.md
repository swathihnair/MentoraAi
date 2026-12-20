# Mentora AI - Project Structure

## Overview
Mentora AI is a full-stack student mentorship platform built with **React + TypeScript** (frontend) and **FastAPI + Python** (backend), with **Supabase** cloud database integration.

---

## 📁 Frontend Structure (React + TypeScript + Vite)

```
frontend/
├── public/                          # Static assets
├── src/
│   ├── App.tsx                     # Main app component & routing
│   ├── main.tsx                    # Entry point
│   ├── index.css                   # Global styles
│   │
│   ├── pages/                      # Page components
│   │   ├── Landing.tsx             # Homepage
│   │   ├── SignUp.tsx              # Basic signup
│   │   ├── SignUpEnhanced.tsx      # Enhanced signup with Supabase integration ⭐
│   │   ├── SignIn.tsx              # Login page
│   │   ├── Dashboard.tsx           # Main dashboard
│   │   ├── Onboarding.tsx          # Onboarding flow
│   │   ├── Profile.tsx             # User profile
│   │   ├── Settings.tsx            # User settings
│   │   ├── AcademicIntelligence.tsx # Academic features
│   │   ├── StudyHub.tsx            # Study materials
│   │   ├── StudyPlanner.tsx        # Study planning
│   │   ├── CareerHub.tsx           # Career guidance
│   │   └── AITutor.tsx             # AI tutoring interface
│   │
│   ├── components/                 # Reusable components
│   │   ├── Layout.tsx              # Layout wrapper
│   │   ├── StudentSignupForm.tsx   # Student signup form component ⭐
│   │   │
│   │   └── Academic/               # Academic-specific components
│   │       ├── CGPADashboard.tsx   # CGPA tracking
│   │       ├── SemesterGradeUpload.tsx # Grade input
│   │       └── TargetCGPAPredictor.tsx  # GPA prediction
│   │
│   ├── services/                   # API & external services
│   │   ├── api.ts                  # Main API client
│   │   ├── academicApi.ts          # Academic endpoints
│   │   ├── supabaseClient.ts       # Supabase initialization ⭐
│   │   └── studentSignupService.ts # Student signup API calls ⭐
│   │
│   ├── context/                    # React context
│   │   └── AuthContext.tsx         # Authentication state
│   │
│   ├── .env                        # Environment variables ⭐
│   ├── vite.config.ts              # Vite build config
│   ├── tsconfig.json               # TypeScript config
│   ├── tailwind.config.js          # Tailwind CSS config
│   ├── postcss.config.js           # PostCSS config
│   └── index.html                  # HTML template
│
├── package.json                    # Dependencies & scripts
└── Dockerfile                      # Docker config
```

**Key Files for Signup:**
- `SignUpEnhanced.tsx` - Main signup page with Supabase integration
- `StudentSignupForm.tsx` - Reusable signup form component
- `studentSignupService.ts` - API calls to backend
- `supabaseClient.ts` - Supabase client initialization

---

## 🔙 Backend Structure (FastAPI + Python)

```
backend/
├── app/
│   ├── main.py                     # FastAPI app initialization & CORS
│   │
│   ├── api/
│   │   └── v1/
│   │       ├── router.py           # Main API router (combines all routes)
│   │       ├── students.py         # Student signup endpoints ⭐
│   │       ├── auth.py             # Authentication endpoints
│   │       ├── academic.py         # Academic tracking endpoints
│   │       ├── career.py           # Career guidance endpoints
│   │       ├── coding.py           # Coding practice endpoints
│   │       ├── leetcode.py         # LeetCode integration
│   │       └── profile.py          # User profile endpoints
│   │
│   ├── models/                     # SQLAlchemy ORM models
│   │   ├── user.py                 # User model
│   │   ├── student_profile.py      # Student profile
│   │   ├── academic.py             # Academic records
│   │   ├── career.py               # Career data
│   │   ├── coding.py               # Coding problems
│   │   ├── subject.py              # Subject definitions
│   │   ├── quiz.py                 # Quiz data
│   │   ├── tutor.py                # Tutor sessions
│   │   ├── planner.py              # Study planning
│   │   ├── flashcard.py            # Flashcards
│   │   ├── resume.py               # Resume data
│   │   ├── notification.py         # Notifications
│   │   ├── learning_event.py       # Learning events
│   │   └── learning_resource.py    # Learning resources
│   │
│   ├── schemas/                    # Pydantic validation schemas
│   │   ├── user.py                 # User request/response schemas
│   │   ├── academic.py             # Academic schemas
│   │   ├── career.py               # Career schemas
│   │   ├── coding.py               # Coding schemas
│   │   └── student_profile.py      # Student profile schemas
│   │
│   ├── services/                   # Business logic
│   │   ├── student_service.py      # Student CRUD operations ⭐
│   │   ├── academic_service.py     # Academic logic
│   │   ├── supabase_service.py     # Supabase integration ⭐
│   │   ├── groq_analysis_service.py # AI analysis (Groq)
│   │   ├── leetcode_service.py     # LeetCode API calls
│   │   ├── codeforces_service.py   # Codeforces API calls
│   │   ├── github_service.py       # GitHub integration
│   │   ├── roadmap_service.py      # Career roadmap generation
│   │   ├── ai_agent_service.py     # AI agents
│   │   └── career_agent_coding.py  # Career coding agent
│   │
│   ├── db/                         # Database configuration
│   │   ├── session.py              # SQLAlchemy session
│   │   ├── base.py                 # Base model
│   │   └── base_class.py           # Base class
│   │
│   ├── core/                       # Core utilities
│   │   ├── config.py               # Settings from .env
│   │   └── security.py             # Security utilities
│   │
│   └── __init__.py
│
├── .env                            # Environment variables ⭐
├── requirements.txt                # Python dependencies
├── Dockerfile                      # Docker config
└── docker-compose.yml              # Multi-container setup
```

**Key Files for Signup:**
- `app/api/v1/students.py` - Signup API endpoints
- `app/services/student_service.py` - Student business logic
- `app/services/supabase_service.py` - Supabase operations
- `app/models/student_profile.py` - Student database model

---

## 🗄️ Database (Supabase + PostgreSQL)

### Supabase Table: `student_signups`
```sql
-- Main signup table
CREATE TABLE student_signups (
  student_id TEXT PRIMARY KEY,
  email TEXT UNIQUE NOT NULL,
  full_name TEXT NOT NULL,
  dream_role TEXT,
  additional_info JSONB,
  status TEXT DEFAULT 'active',
  created_at TIMESTAMP DEFAULT now(),
  updated_at TIMESTAMP DEFAULT now()
);
```

### Other Tables (SQLite locally):
- `users` - User accounts
- `student_profiles` - Profile info
- `academic_records` - Grades & GPA
- `coding_problems` - LeetCode/Codeforces data
- `quizzes` - Quiz results
- `study_plans` - Personalized study plans

---

## 🔄 Data Flow: Signup Process

```
User Form Input (React)
        ↓
SignUpEnhanced.tsx (UI)
        ↓
studentSignupService.ts (HTTP POST)
        ↓
Backend: POST /api/v1/students/student-signup
        ↓
app/api/v1/students.py (Route Handler)
        ↓
app/services/student_service.py (Business Logic)
        ↓
app/services/supabase_service.py (Cloud DB)
        ↓
Supabase: student_signups table
        ↓
✅ Data persisted
```

---

## 🚀 Tech Stack Summary

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | React 18 | UI framework |
| | TypeScript | Type safety |
| | Vite | Build tool |
| | Tailwind CSS | Styling |
| **Backend** | FastAPI | API framework |
| | Python 3.12 | Runtime |
| | SQLAlchemy | ORM (local DB) |
| **Database** | Supabase | Cloud PostgreSQL |
| | SQLite | Local development |
| **APIs** | Groq | AI analysis |
| | LeetCode | Coding problems |
| | Codeforces | Competitive programming |
| | GitHub | Portfolio tracking |

---

## 📊 Key Statistics

- **Frontend Files:** 25 TypeScript/React files
- **Backend Files:** 50+ Python files
- **Database Tables:** 15+ tables (mix of SQLite + Supabase)
- **API Endpoints:** 50+ endpoints across v1
- **Components:** 15+ reusable React components
- **Services:** 10+ backend business logic services

---

## 🎯 Current Status

✅ **Student Signup System Working:**
- Frontend signup form → Backend API → Supabase cloud storage
- Both servers running (Vite 5173, FastAPI 8000)
- Data persisting in Supabase `student_signups` table
- Publishable key authentication configured
- RLS disabled for testing

---

## 🔗 Environment Variables

**Frontend (.env)**
```
VITE_SUPABASE_ANON_KEY=sb_publishable_tMbN8kKDofUU-ZIj0YFvWQ_8FzljxSd
```

**Backend (.env)**
```
SUPABASE_URL=https://tcqitommoqxmlmsiaruy.supabase.co
SUPABASE_KEY=sb_secret_IRuxOxUcEZ51_4URBgpLvQ_D8v2ZQLM
```

---

## 📝 How to Navigate

1. **To add a new feature:** Add page → Add route in App.tsx → Create component → Create service
2. **To add API endpoint:** Create route in `students.py` → Add service logic in `student_service.py`
3. **To modify database:** Update model in `models/` → Update schema in `schemas/` → Run migration
4. **To test signup:** Use `SignUpEnhanced.tsx` → Check Supabase console

---

**Last Updated:** Dec 18, 2024
**Running Servers:** ✅ Frontend (5173) | ✅ Backend (8000)
