# 🚀 Quick Start Guide - Mentora AI

## ✅ Frontend is Running!

Your frontend is now live at: **http://localhost:5173**

You can visit it and see the beautiful comic-book interface, but authentication won't work yet without the backend.

## 📝 Current Status

✅ **Frontend**: Running on http://localhost:5173
❌ **Backend**: Not yet running (requires setup)

## 🔧 To Complete the Setup

### Option 1: Install PostgreSQL (Recommended for Full Features)

1. **Install PostgreSQL 15+**
   - Download from: https://www.postgresql.org/download/windows/
   - During installation, remember your postgres password
   
2. **Install pgvector extension**
   ```cmd
   REM After PostgreSQL installation
   psql -U postgres
   CREATE EXTENSION vector;
   ```

3. **Update .env file** with your PostgreSQL credentials:
   ```
   DATABASE_URL=postgresql://postgres:your_password@localhost:5432/mentora_db
   ```

4. **Install backend dependencies**:
   ```cmd
   cd backend
   venv\Scripts\activate
   pip install -r requirements.txt
   ```

5. **Run migrations**:
   ```cmd
   alembic upgrade head
   ```

6. **Start backend**:
   ```cmd
   uvicorn app.main:app --reload
   ```

### Option 2: Use SQLite (Quick Demo - Limited Features)

The project is already configured for SQLite for quick testing!

1. **Open a new terminal and run**:
   ```cmd
   cd backend
   venv\Scripts\activate
   
   REM Wait for pip to finish installing (may take 5-10 minutes)
   REM The installation was started but not completed
   ```

2. **After pip installation completes, run**:
   ```cmd
   alembic upgrade head
   uvicorn app.main:app --reload
   ```

## 🎨 What You Can See Now (Frontend Only)

Visit http://localhost:5173 to see:
- ✅ Beautiful comic-book landing page
- ✅ Responsive design system
- ✅ Navigation UI
- ✅ Sign up/sign in forms (non-functional without backend)
- ✅ All page layouts

## 🎯 What Works with Full Setup

Once the backend is running:
1. ✅ User registration and authentication
2. ✅ Profile creation and onboarding
3. ✅ Personalized dashboard
4. ✅ Navigation between all modules
5. ✅ Profile management

## 🐛 Troubleshooting

### Frontend Issues
```cmd
cd frontend
npm install
npm run dev
```

### Backend Not Installing
The backend requires build tools. If pip install is taking too long:
1. Cancel with Ctrl+C
2. Install Visual C++ Build Tools from Microsoft
3. Try again

### Port Already in Use
```cmd
REM Find and kill the process using the port
netstat -ano | findstr :5173
taskkill /PID <process_id> /F
```

## 📚 Next Steps

1. **Explore the UI**: Browse the landing page and designs
2. **Setup Backend**: Follow Option 1 or 2 above
3. **Create an Account**: Once backend is running
4. **Start Implementing Features**: See IMPLEMENTATION_STATUS.md

## 🎨 Design Highlights

The app features a unique comic-book aesthetic:
- Warm off-white paper backgrounds
- Thick ink-black borders
- Hand-drawn elements
- Speech bubbles and panels
- NO generic SaaS gradients!

## 💡 Pro Tips

- Frontend dev server has hot-reload enabled
- Backend will auto-reload on code changes with --reload flag
- Check http://localhost:8000/docs for API documentation (when backend runs)
- All environment config is in the .env file

---

**Current Time**: The frontend is running and waiting for you!
**Next**: Install PostgreSQL or wait for pip to complete, then start the backend
