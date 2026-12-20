# Mentora AI - Complete Project Structure

## 📁 Root Directory Structure

```
d:\mentora\MentoraAi\
├── 📁 frontend/                    ← React application
├── 📁 backend/                     ← FastAPI server
├── 📁 .git/                        ← Git version control
├── mentora.db                      ← SQLite database
├── docker-compose.yml              ← Docker configuration
├── README.md                       ← Project overview
├── NEXT_STEPS_ACTION_PLAN.md       ← What to do next
├── FRONTEND_VS_BACKEND.md          ← Frontend vs Backend guide
├── LANGUAGES_USED.md               ← Languages breakdown
└── [Other documentation files]
```

---

## 🎨 **Frontend Structure** (`d:\mentora\MentoraAi\frontend\`)

```
frontend/
├── src/                            ← Source code (TypeScript/React)
│   ├── 📁 pages/                   ← Page components
│   │   ├── Landing.tsx             ← Home page
│   │   ├── SignUpEnhanced.tsx       ← Multi-step signup form ⭐
│   │   ├── SignUp.tsx              ← Simple signup
│   │   ├── SignIn.tsx              ← Login page
│   │   ├── Dashboard.tsx           ← Main dashboard
│   │   ├── AITutor.tsx             ← AI chat interface
│   │   ├── StudyHub.tsx            ← Study resources
│   │   ├── StudyPlanner.tsx        ← Plan studies
│   │   ├── AcademicIntelligence.tsx ← CGPA tracking
│   │   ├── CareerHub.tsx           ← Career info
│   │   ├── Profile.tsx             ← User profile
│   │   ├── Settings.tsx            ← Settings page
│   │   ├── Onboarding.tsx          ← First-time setup
│   │   └── [Other pages]
│   │
│   ├── 📁 components/              ← Reusable components
│   │   ├── Layout.tsx              ← Main layout (sidebar, header)
│   │   ├── StudentSignupForm.tsx   ← Signup form component ⭐
│   │   ├── 📁 Academic/            ← Academic components
│   │   │   ├── CGPADashboard.tsx
│   │   │   ├── SemesterGradeUpload.tsx
│   │   │   └── TargetCGPAPredictor.tsx
│   │   └── [Other components]
│   │
│   ├── 📁 services/                ← API and Supabase services
│   │   ├── api.ts                  ← Backend API client
│   │   ├── academicApi.ts          ← Academic API calls
│   │   ├── supabaseClient.ts        ← Supabase setup ⭐
│   │   ├── studentSignupService.ts ← Student signup functions ⭐
│   │   └── [Other services]
│   │
│   ├── 📁 context/                 ← React Context (state management)
│   │   └── AuthContext.tsx         ← Authentication state
│   │
│   ├── App.tsx                     ← Main app file (routing)
│   ├── main.tsx                    ← Entry point
│   └── index.css                   ← Global styles
│
├── 📁 public/                      ← Static files
├── index.html                      ← HTML template
├── package.json                    ← NPM dependencies
├── package-lock.json               ← Dependency lock file
├── tsconfig.json                   ← TypeScript config
├── tsconfig.node.json              ← TypeScript config for build
├── vite.config.ts                  ← Vite configuration
├── tailwind.config.js              ← Tailwind CSS config
├── postcss.config.js               ← PostCSS config
├── .env                            ← Environment variables ⭐
├── Dockerfile                      ← Docker build file
└── [Build files]
```

---

## ⚙️ **Backend Structure** (`d:\mentora\MentoraAi\backend\`)

```
backend/
├── app/                            ← Main application code
│   ├── 📁 api/                     ← API endpoints
│   │   └── 📁 v1/                  ← Version 1 of API
│   │       ├── router.py           ← Combines all routes
│   │       ├── auth.py             ← Sign up, login endpoints
│   │       ├── students.py         ← Student signup endpoints ⭐
│   │       ├── profile.py          ← User profile endpoints
│   │       ├── academic.py         ← Academic tracking endpoints
│   │       ├── career.py           ← Career endpoints
│   │       ├── coding.py           ← Coding endpoints
│   │       ├── leetcode.py         ← LeetCode endpoints
│   │       └── [Other endpoints]
│   │
│   ├── 📁 models/                  ← Database models
│   │   ├── user.py                 ← User model ⭐
│   │   ├── student_profile.py      ← Student profile model
│   │   ├── academic.py             ← Academic records model
│   │   ├── resume.py               ← Resume model
│   │   ├── flashcard.py            ← Flashcard model
│   │   ├── quiz.py                 ← Quiz model
│   │   ├── planner.py              ← Study plan model
│   │   └── [Other models]
│   │
│   ├── 📁 schemas/                 ← Pydantic validation schemas
│   │   ├── user.py                 ← User data validation
│   │   ├── academic.py             ← Academic data validation
│   │   ├── career.py               ← Career data validation
│   │   ├── student_profile.py      ← Student profile validation
│   │   └── [Other schemas]
│   │
│   ├── 📁 services/                ← Business logic
│   │   ├── student_service.py      ← Student operations ⭐
│   │   ├── supabase_service.py     ← Supabase operations ⭐
│   │   ├── academic_service.py     ← Academic calculations
│   │   ├── career_agent_coding.py  ← Career recommendations
│   │   ├── github_service.py       ← GitHub integration
│   │   ├── leetcode_service.py     ← LeetCode integration
│   │   ├── roadmap_service.py      ← Learning roadmap
│   │   └── [Other services]
│   │
│   ├── 📁 core/                    ← Core configuration
│   │   ├── config.py               ← Settings & environment ⭐
│   │   └── security.py             ← Password hashing, JWT
│   │
│   ├── 📁 db/                      ← Database configuration
│   │   ├── base.py                 ← SQLAlchemy base
│   │   ├── base_class.py           ← Base model class
│   │   └── session.py              ← Database connection ⭐
│   │
│   ├── main.py                     ← FastAPI app creation ⭐
│   └── __init__.py                 ← Python package marker
│
├── 📁 alembic/                     ← Database migrations
│   ├── versions/                   ← Migration versions
│   ├── env.py                      ← Migration config
│   └── script.py.mako              ← Migration template
│
├── alembic.ini                     ← Alembic configuration
├── requirements.txt                ← Python dependencies
├── pytest.ini                      ← Pytest configuration
├── .env                            ← Environment variables ⭐
├── Dockerfile                      ← Docker build file
│
├── 📁 Test files
│   ├── test_auth.py
│   ├── test_signup.py
│   ├── test_academic.py
│   └── [Other tests]
│
└── mentora.db                      ← SQLite database
```

---

## 📊 **Key Files Explained**

### Frontend Key Files

| File | Purpose |
|------|---------|
| `src/App.tsx` | Main app, routing definition |
| `src/pages/SignUpEnhanced.tsx` | Multi-step signup form ⭐ |
| `src/components/StudentSignupForm.tsx` | Signup form component ⭐ |
| `src/services/studentSignupService.ts` | Supabase student functions ⭐ |
| `src/services/supabaseClient.ts` | Supabase client setup ⭐ |
| `src/context/AuthContext.tsx` | Authentication state |
| `src/components/Layout.tsx` | Main layout wrapper |
| `.env` | Environment variables ⭐ |
| `package.json` | Dependencies & scripts |
| `vite.config.ts` | Build configuration |

### Backend Key Files

| File | Purpose |
|------|---------|
| `app/main.py` | FastAPI app creation ⭐ |
| `app/api/v1/router.py` | Combines all routes |
| `app/api/v1/auth.py` | Sign up, login endpoints ⭐ |
| `app/api/v1/students.py` | Student signup endpoints ⭐ |
| `app/models/user.py` | User database model ⭐ |
| `app/services/student_service.py` | Student operations ⭐ |
| `app/services/supabase_service.py` | Supabase operations ⭐ |
| `app/core/config.py` | Settings & configuration ⭐ |
| `app/db/session.py` | Database connection ⭐ |
| `app/core/security.py` | Password & JWT handling |
| `.env` | Environment variables ⭐ |
| `requirements.txt` | Python dependencies |

---

## 🗄️ **Database Structure**

### SQLite Tables (Local)
```
mentora.db
├── users                    ← User accounts
├── student_profiles         ← Student details
├── study_sessions          ← Learning sessions
├── study_plans             ← Study planning
├── flashcards              ← Flashcard content
├── flashcard_progress      ← Flashcard progress
├── quizzes                 ← Quiz content
├── quiz_questions          ← Quiz questions
├── quiz_attempts           ← Quiz attempts
├── notifications           ← User notifications
├── academics               ← Academic records
├── resumes                 ← Resume data
├── planner                 ← Planning records
└── [Other tables]
```

### Supabase Tables (Cloud)
```
student_signups            ← Student signup records ⭐
├── student_id (PRIMARY KEY)
├── email
├── full_name
├── dream_role
├── additional_info
├── status
├── created_at
└── updated_at
```

---

## 🔄 **Data Flow**

```
User Browser (Frontend)
    ↓
1. User fills signup form
    ↓
2. Frontend sends to Backend API
    ↓
Backend (FastAPI)
    ↓
3. Validate data
    ↓
4. Create user in SQLite
    ↓
5. Create student record in Supabase
    ↓
6. Send response back to Frontend
    ↓
Frontend
    ↓
7. Show success message
    ↓
8. Redirect to dashboard
```

---

## 📦 **Dependencies**

### Frontend (package.json)
```json
{
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^7.18.8",
    "react-hook-form": "^7.49.3",
    "@hookform/resolvers": "^3.3.4",
    "@supabase/supabase-js": "^2.38.0",
    "zod": "^4.6.7",
    "axios": "^1.6.5",
    "lucide-react": "^0.309.0",
    "recharts": "^2.10.3",
    "tailwindcss": "^3.4.1"
  }
}
```

### Backend (requirements.txt)
```
fastapi==0.109.0
uvicorn==0.27.0
sqlalchemy==2.0.25
pydantic==2.5.3
python-jose==3.3.0
passlib==1.7.4
python-dotenv==1.0.0
requests==2.31.0
supabase==2.0.3
```

---

## 🎯 **Important Directories**

### Frontend
- `src/` - All source code (TypeScript/React)
- `public/` - Static files
- `.env` - Environment variables

### Backend
- `app/` - All application code (Python)
- `alembic/` - Database migrations
- `.env` - Environment variables

### Root
- `mentora.db` - SQLite database (local)
- `docker-compose.yml` - Docker setup

---

## 📋 **File Naming Conventions**

### Frontend
- `.tsx` - React components with TypeScript
- `.ts` - TypeScript utilities
- `.css` - Stylesheets
- `.json` - Configuration files

### Backend
- `.py` - Python files
- `.ini` - Configuration files
- `.sql` - Database migrations

---

## 🚀 **Where to Make Changes**

### To Add Frontend Features
Edit files in: `frontend/src/`
- Add new page: `src/pages/NewPage.tsx`
- Add new component: `src/components/NewComponent.tsx`
- Add new service: `src/services/newService.ts`

### To Add Backend Features
Edit files in: `backend/app/`
- Add new endpoint: `app/api/v1/new_feature.py`
- Add new model: `app/models/new_model.py`
- Add new service: `app/services/new_service.py`

### To Add Database Features
Edit files in: `backend/alembic/versions/`
- Create new migration

---

## 📊 **Project Statistics**

| Metric | Count |
|--------|-------|
| **Frontend Files** | 30+ |
| **Backend Files** | 25+ |
| **Database Tables** | 15+ |
| **API Endpoints** | 30+ |
| **React Components** | 20+ |
| **Python Services** | 10+ |
| **Total Lines of Code** | 12,000+ |

---

## 🎓 **Quick Navigation**

### Frontend Development
```
frontend/
├── Want to add a page? → src/pages/
├── Want to add a component? → src/components/
├── Want to add styling? → src/index.css
├── Want to call backend? → src/services/
└── Want to manage state? → src/context/
```

### Backend Development
```
backend/
├── Want to add an endpoint? → app/api/v1/
├── Want to add a model? → app/models/
├── Want to add logic? → app/services/
├── Want to change database? → alembic/versions/
└── Want to change config? → app/core/config.py
```

---

## 🔐 **Environment Variables**

### Frontend (.env)
```env
VITE_API_URL=http://localhost:8000
VITE_SUPABASE_URL=https://tcqitommoqxmlmsiaruy.supabase.co
VITE_SUPABASE_ANON_KEY=sb_publishable_...
```

### Backend (.env)
```env
SECRET_KEY=your-secret-key
SUPABASE_URL=https://tcqitommoqxmlmsiaruy.supabase.co
SUPABASE_KEY=sb_secret_...
```

---

## 🎯 **Summary**

Your project structure:
- ✅ **Frontend**: React + TypeScript in `frontend/src/`
- ✅ **Backend**: FastAPI + Python in `backend/app/`
- ✅ **Database**: SQLite locally + Supabase cloud
- ✅ **Config**: Environment variables in `.env` files

**Everything is organized and ready for development!** 🚀
