# Mentora AI - Quick Reference

## 🚀 Current Status
- **Frontend**: Running on http://localhost:5173
- **Backend**: Running on http://localhost:8000
- **Database**: SQLite (mentora.db)
- **Storage**: Supabase Cloud

## 📍 Key URLs
| Service | URL | Purpose |
|---------|-----|---------|
| Frontend | http://localhost:5173 | Web application |
| Backend | http://localhost:8000 | API server |
| API Docs | http://localhost:8000/docs | Interactive API documentation |
| Supabase | https://supabase.com | Cloud storage & database |

## 🗂️ Project Structure
```
MentoraAi/
├── frontend/              # React + TypeScript + Vite
│   ├── src/
│   │   ├── pages/        # Page components
│   │   ├── components/   # Reusable components
│   │   ├── services/     # API & Supabase clients
│   │   ├── context/      # Context providers
│   │   └── App.tsx       # Main router
│   └── .env              # Environment variables
│
├── backend/              # FastAPI + Python
│   ├── app/
│   │   ├── api/         # API endpoints
│   │   ├── models/      # Database models
│   │   ├── services/    # Business logic & Supabase
│   │   ├── core/        # Configuration
│   │   └── main.py      # Entry point
│   ├── requirements.txt  # Python dependencies
│   └── .env             # Environment variables
│
├── mentora.db           # SQLite database (local)
├── SUPABASE_INTEGRATION.md
├── SETUP_COMPLETE.md
└── QUICK_REFERENCE.md   # This file
```

## 🔧 Available Commands

### Frontend
```bash
cd frontend
npm run dev      # Start dev server (port 5173)
npm run build    # Build for production
npm run lint     # Run ESLint
npm test         # Run tests
```

### Backend
```bash
cd backend
python -m uvicorn app.main:app --reload   # Start dev server (port 8000)
python -m pytest                           # Run tests
python init_db.py                          # Initialize database
```

## 📦 Dependencies Added

### Backend
- `supabase==2.0.3` - Supabase Python client

### Frontend
- `@supabase/supabase-js==2.38.0` - Supabase JavaScript client

## 🧠 Main Features

### Authentication
- Sign up / Sign in
- JWT token-based auth
- User profile management

### Learning
- AI Tutor (ChatGPT-powered)
- Study Hub
- Study Planner
- Flashcard system
- Quiz system

### Academics
- CGPA tracking
- Grade management
- Semester tracking
- Target CGPA prediction

### Career
- Career recommendations
- Resume management
- Job tracking

## 📁 File Structure

### Key Frontend Files
- `src/App.tsx` - Main router
- `src/context/AuthContext.tsx` - Authentication context
- `src/services/api.ts` - Backend API client
- `src/services/supabaseClient.ts` - Supabase client
- `src/components/Layout.tsx` - Main layout
- `src/pages/Dashboard.tsx` - Main dashboard

### Key Backend Files
- `app/main.py` - FastAPI app entry point
- `app/api/v1/router.py` - API route collector
- `app/core/config.py` - Configuration
- `app/services/supabase_service.py` - Supabase integration
- `app/db/session.py` - Database connection

## 🔐 Environment Variables

### Backend (.env)
```
SECRET_KEY=your-secret-key-change-in-production
DEBUG=True
SUPABASE_URL=https://tcqitommoqxmlmsiaruy.supabase.co
SUPABASE_KEY=sb_secret_IRuxOxUcEZ51_4URBgpLvQ_D8v2ZQLM
```

### Frontend (.env)
```
VITE_API_URL=http://localhost:8000
VITE_SUPABASE_URL=https://tcqitommoqxmlmsiaruy.supabase.co
VITE_SUPABASE_ANON_KEY=sb_secret_IRuxOxUcEZ51_4URBgpLvQ_D8v2ZQLM
```

## 🗄️ Database Models

- `User` - User accounts
- `StudentProfile` - Student information
- `StudySession` - Learning sessions
- `StudyPlan` - Study plans
- `Flashcard` - Flashcard content
- `Quiz` - Quiz content
- `Notification` - User notifications
- `Resume` - User resumes
- `Academic` - Academic records
- `Planner` - Planning records

## 🔗 API Endpoints

Access `/docs` for interactive documentation.

### Auth
- `POST /api/v1/auth/signup` - Register new user
- `POST /api/v1/auth/signin` - Login user
- `GET /api/v1/auth/me` - Get current user

### Academic
- `GET /api/v1/academic/grades` - Get grades
- `POST /api/v1/academic/grades` - Add grade
- `GET /api/v1/academic/cgpa` - Get CGPA

### Study
- `GET /api/v1/study/sessions` - Get study sessions
- `POST /api/v1/study/sessions` - Create session
- `GET /api/v1/study/plans` - Get plans

## 🧪 Testing

### Frontend Tests
```bash
npm test
```

### Backend Tests
```bash
python -m pytest
```

## 📝 Common Tasks

### Add a new page
1. Create component in `frontend/src/pages/`
2. Import in `App.tsx`
3. Add route in `<Routes>`
4. Add navigation in `Layout.tsx`

### Add a new API endpoint
1. Create handler in `backend/app/api/v1/[module].py`
2. Add to `backend/app/api/v1/router.py`
3. Create service in `backend/app/services/`
4. Create API client in `frontend/src/services/`

### Upload a file
**Backend:**
```python
from app.services.supabase_service import SupabaseService
SupabaseService.upload_file("bucket", "path", file_data)
```

**Frontend:**
```typescript
import { uploadFile } from '@/services/supabaseClient'
const { success, path } = await uploadFile('bucket', 'path', file)
```

## 🐛 Debug Tips

### Frontend Issues
- Check browser console (F12)
- Check network tab for API calls
- Check terminal for Vite errors

### Backend Issues
- Check terminal for FastAPI errors
- Check http://localhost:8000/docs
- Enable DEBUG=True in .env
- Check SQLite database: `sqlite3 mentora.db`

## 🚀 Deployment

1. Build frontend: `npm run build`
2. Build backend: `pip install -r requirements.txt`
3. Set environment variables in deployment platform
4. Run backend: `uvicorn app.main:app`
5. Serve frontend build directory

## 📚 Documentation

- **Full Supabase Guide**: `SUPABASE_INTEGRATION.md`
- **Setup Details**: `SETUP_COMPLETE.md`
- **API Docs**: http://localhost:8000/docs
- **Frontend**: React 18, TypeScript, Tailwind CSS
- **Backend**: FastAPI, SQLAlchemy, Pydantic

## 🤝 Need Help?

1. Check the documentation files
2. Review API docs at `/docs`
3. Check error messages in console
4. Review commit history for changes

---

**Last Updated**: 2026-12-18
**Status**: ✅ Ready for Development
