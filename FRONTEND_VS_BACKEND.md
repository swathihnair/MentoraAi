# Mentora AI: Current Frontend and Backend

## Overview

Mentora AI is a full-stack student learning and career platform. The frontend provides the browser interface; the backend exposes authenticated APIs and reads or writes application data.

## Frontend

- **Location:** `frontend/`
- **Stack:** React 18, TypeScript, Vite, Tailwind CSS, React Router, Axios, and Recharts.
- **Entry point:** `frontend/src/main.tsx`
- **App and routes:** `frontend/src/App.tsx`
- **Pages:** `frontend/src/pages/`
- **Shared UI:** `frontend/src/components/`
- **API clients:** `frontend/src/services/`
- **Development URL:** http://localhost:5173

The Academic Intelligence page is `frontend/src/pages/AcademicIntelligence.tsx`. It includes:

- A CGPA dashboard using saved semester grade cards.
- Grade-card PDF upload and verification.
- A target CGPA planner for semesters without saved grade cards.
- Subject-level minimum-grade recommendations and selectable grade scenarios that update the projected final CGPA.

Target planner credits are whole numbers from 1 to 5. Planner calculations are sent to the backend and are not saved as grade-card records.

The protected `/planner` route provides an Academic Calendar and Subject & Exam Configuration. Calendar events remain in per-user browser local storage. Subjects, units, and topics are stored through authenticated backend APIs. Exam configuration is attached to an existing calendar event ID and stores subject/topic links on the existing `exams` model; it does not create a second calendar.

The Study Planner also lets each student configure weekly availability, study/session limits, preferred study periods, recurring unavailable periods, and exam-revision preferences. Those preferences are saved through the authenticated `/api/v1/planner/availability` API in a separate user-scoped table. One-time commitments reuse calendar events marked “Unavailable for study” and remain in the existing per-user calendar storage.

## Backend

- **Location:** `backend/`
- **Stack:** Python, FastAPI, SQLAlchemy, Pydantic, and Uvicorn.
- **Application entry point:** `backend/app/main.py`
- **API router:** `backend/app/api/v1/router.py`
- **Database models:** `backend/app/models/`
- **Request and response schemas:** `backend/app/schemas/`
- **Business logic:** `backend/app/services/`
- **Default development URL:** http://localhost:8000
- **Interactive API documentation:** http://localhost:8000/docs
- **Health check:** http://localhost:8000/health

The API is versioned under `/api/v1`. Current route groups include authentication, profile, coding, career, LeetCode, academic, planner, students, and ATS.

The Academic API is under `/api/v1/academic`. Its target-predictor endpoint uses the student's verified grade-card data and the remaining subjects submitted by the frontend. It rejects semesters that already have verified grade cards and validates target subject credits as whole numbers from 1 to 5.

Study Planner APIs are under `/api/v1/planner`. Subject, unit, topic, and exam configuration records are scoped to the authenticated user. Topic records include difficulty, progress status, and weak-area selection.

`GET` and `PUT /api/v1/planner/availability` load and save weekly study preferences. The dedicated `study_availability_preferences` table does not alter generated `study_plans` or `study_sessions`.

## Database and Configuration

The backend connects to the database specified by `DATABASE_URL`. This workspace has been run with a local MySQL database. Database credentials and `SECRET_KEY` belong in a local environment configuration; do not commit credentials or share them.

Academic grade-card records are stored in the `semester_grade_cards` and `semester_course_grades` tables. Target-planner inputs are calculated on request and do not require additional database columns.

The Study Planner migration extends `subjects`, `topics`, and `exams`, creates `subject_units`, and adds exam-to-subject/topic link tables. Existing rows are preserved; legacy global subjects remain unassigned and are not exposed as a user's planner subjects.

The availability migration adds only `study_availability_preferences`; it does not update or remove existing subject, topic, exam, or study-plan records.

## Running Locally

Open two PowerShell terminals from the repository root.

### Frontend

```powershell
Set-Location .\frontend
npm install
npm run dev
```

### Backend

Configure `DATABASE_URL` and `SECRET_KEY` in the backend's local environment, then run:

```powershell
Set-Location .\backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The frontend is available at http://localhost:5173. By default, the API and API documentation are available at http://localhost:8000 and http://localhost:8000/docs. The current running backend is using http://localhost:8001 and http://localhost:8001/docs.

If port 8000 is occupied by an older backend process, run the updated backend on port 8001 and start Vite with `$env:VITE_API_URL = 'http://localhost:8001'` before `npm run dev`. The current development instance uses port 8001 for this reason.

## Useful Checks

```powershell
# Frontend type-check and production build
Set-Location .\frontend
npm run build

# Academic backend tests
Set-Location ..\backend
python -m pytest test_academic_feature.py -q
```
