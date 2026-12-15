# 🚀 Signup System - Quick Start Guide

## ✅ What's Ready

Your complete signup system is ready to use! Here's what was built:

- ✅ 4-step guided signup flow
- ✅ Student ID capture (unique identifier)
- ✅ Dream role selection (8 career paths)
- ✅ LeetCode profile verification
- ✅ AI-powered roadmap generation with Grok API
- ✅ Automatic profile analysis
- ✅ Zero build errors

---

## 🏃 Getting Started in 3 Steps

### Step 1: Start Backend
```bash
# Terminal 1
cd backend
python app/main.py

# Should see:
# INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Step 2: Start Frontend
```bash
# Terminal 2
cd frontend
npm run dev

# Should see:
# VITE v5.0.0  ready in XXX ms
# Local: http://localhost:5173/
```

### Step 3: Try Signup
```
1. Open http://localhost:5173
2. Click "Get Started" or "Sign Up" button
3. Follow the 4-step form
4. Submit
5. See dashboard with your roadmap!
```

---

## 📝 Test Data

### Test Account 1 (Beginner)
```
Name: Priya Singh
Student ID: CSE2024045
Email: priya@test.com
Password: password123
Dream Role: Software Engineer
LeetCode: (optional)
```

### Test Account 2 (Intermediate)
```
Name: Raj Patel
Student ID: CSE2024032
Email: raj@test.com
Password: password123
Dream Role: FAANG Engineer
LeetCode: tourist (or use your own)
```

### Test Account 3 (Undecided)
```
Name: Ananya Kumar
Student ID: CSE2024067
Email: ananya@test.com
Password: password123
Dream Role: Other
LeetCode: (leave empty)
```

---

## 🎯 What to Test

### Basic Signup Flow
- [ ] Go to `/signup`
- [ ] Fill all fields in step 1
- [ ] Select dream role in step 2
- [ ] (Optional) Enter LeetCode username in step 3
- [ ] Review summary in step 4
- [ ] Click "Create Account"
- [ ] Should redirect to dashboard

### Validation Tests
- [ ] Try signup without name → Error
- [ ] Try signup without student ID → Error
- [ ] Try signup without email → Error
- [ ] Try password with < 6 chars → Error
- [ ] Use duplicate email → Error message
- [ ] Use duplicate student ID → Error message

### LeetCode Integration
- [ ] Enter valid LeetCode username (e.g., "tourist")
- [ ] Click "Verify" button
- [ ] Should show ✓ if profile found
- [ ] Check green checkmark appears
- [ ] Stats should load in background

### Database Check
```bash
# After creating account, check:
sqlite3 backend/mentora.db

# See your user
SELECT id, email, full_name, student_id FROM users WHERE email='priya@test.com';

# See your profile
SELECT dream_role, leetcode_username FROM student_profiles 
WHERE user_id=(SELECT id FROM users WHERE email='priya@test.com');
```

---

## 🤖 AI & Roadmap Generation

### Automatic Roadmap
When you signup:
1. Backend creates user & profile
2. Backend queues roadmap generation
3. Grok AI generates personalized roadmap (if key configured)
4. Roadmap appears on your dashboard

### Fallback Mode
If Grok AI is unavailable:
- System uses template roadmaps
- One template per dream role
- Still professional & comprehensive
- No errors, just graceful degradation

### Monitor Generation
```bash
# Check backend logs for:
"Generated roadmap for [role] using Grok AI"

# Or if using fallback:
"Grok API key not configured. Using template roadmap."
```

---

## 🔑 Grok API Configuration

### Key Setup
```bash
# Your Grok API key is already in backend/.env
GROK_API_KEY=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
```

### How It Works
1. User selects dream role during signup
2. Backend creates account
3. AI Service calls Grok API
4. Grok generates 4-phase roadmap
5. System saves to database
6. User sees it on dashboard

### What Grok Knows
- Dream role/career goal
- LeetCode username & stats (if connected)
- Skill level (beginner/intermediate/advanced)
- Available time for learning

### What Grok Generates
- 4-phase personalized roadmap
- Specific topics per phase
- LeetCode problem recommendations
- Project milestones
- Timeline & hours per week

---

## 🎓 Dream Roles Available

When user reaches step 2, they see:

1. **💻 Software Engineer** - Build applications, master DSA
2. **🚀 FAANG Engineer** - Prepare for top company interviews
3. **⚙️ Backend Developer** - Build APIs and scalable systems
4. **🌐 Full Stack Developer** - Master frontend and backend
5. **📊 Data Engineer** - Work with big data platforms
6. **🤖 AI/ML Engineer** - Build intelligent systems
7. **🔧 DevOps Engineer** - Manage infrastructure
8. **🎯 Other** - Custom goal (user enters)

---

## 📊 Data Captured

### During Signup
- **Name** - Full name of student
- **Student ID** - Unique identifier (CSE2024045, etc)
- **Email** - University/personal email
- **Password** - Securely hashed, 6+ chars
- **Dream Role** - Career goal selected
- **LeetCode** - Optional connected account

### Stored in Database
- **users table** - email, name, student_id, hashed password
- **student_profiles table** - dream_role, leetcode_username, other preferences
- **coding_roadmaps** - AI-generated roadmap for user

### Used For
- Personalized learning recommendations
- Roadmap generation
- Progress tracking
- Analytics & insights
- Notifications & reminders

---

## 🔐 Security Notes

### What's Protected
✅ Passwords hashed with bcrypt  
✅ Student ID uniqueness enforced  
✅ Email uniqueness enforced  
✅ LeetCode username validated  
✅ No credentials stored  
✅ API endpoints authenticated  

### What's Public
- LeetCode username (by design)
- Dream role (visible to user only)
- Student ID (institutional identifier)

### Privacy
- Only public LeetCode data accessed
- No tokens stored
- User can disconnect LeetCode anytime
- All data encrypted in transit (HTTPS)

---

## 🐛 Troubleshooting

### "Student ID already registered"
```
Student ID must be unique. 
Use a different ID or add test prefix.
Example: TEST_CSE2024045
```

### "Email already registered"
```
Email was already used to signup.
Try different email: priya_new@test.com
```

### "LeetCode username not found"
```
Reasons:
1. Username might be incorrect
2. Profile might be private (make it public!)
3. LeetCode API might be down
4. Username has special characters

Solution: Make profile public on LeetCode first
```

### "Roadmap not generating"
```
Check:
1. Backend is running: curl http://localhost:8000/health
2. Grok API key in .env: GROK_API_KEY=...
3. Backend logs for errors
4. Network connectivity

If still issues:
- Try signup with no LeetCode username first
- Check if template roadmap appears
```

### "Build error: student_id not found"
```
Make sure you:
1. npm install (frontend)
2. npm run build
3. Check for TypeScript errors
4. All imports are correct
```

---

## 📈 Metrics to Track

After launch, monitor:

| Metric | What It Tells |
|--------|---------------|
| Signup completion rate | Is form too long? |
| Dream role distribution | What goals are popular? |
| LeetCode connection rate | Are users sharing profiles? |
| Roadmap generation time | Is Grok API fast enough? |
| Time to first roadmap | User experience quality |
| Account creation success | Any errors or failures? |

---

## 🎯 What Happens After Signup

1. **User created** in database
2. **Profile created** with dream_role
3. **Roadmap queued** for generation
4. **Token issued** to user
5. **User redirected** to dashboard
6. **Background task runs**:
   - Fetches LeetCode profile (if username provided)
   - Analyzes skill level
   - Calls Grok AI
   - Generates roadmap
   - Saves to database
7. **Dashboard updates** with roadmap
8. **User sees** personalized greeting & roadmap

---

## 🛠️ Configuration Files

### Key Files Modified
```
backend/
├── app/models/user.py                    ← Added student_id
├── app/schemas/user.py                   ← Added student_id field
├── app/api/v1/auth.py                    ← Updated signup endpoint
├── app/services/ai_agent_service.py      ← NEW: AI integration
└── .env                                  ← Added GROK_API_KEY

frontend/
├── src/pages/SignUpEnhanced.tsx          ← Added studentId field
├── src/pages/App.tsx                     ← Route to SignUpEnhanced
├── src/context/AuthContext.tsx           ← Updated signUp signature
└── src/services/api.ts                   ← Updated signup payload
```

---

## 📚 Documentation

For more details, see:
- `ENHANCED_SIGNUP_SYSTEM.md` - Complete system documentation
- `Complete Signup System Implementation Summary` - Implementation details
- `API_KEYS_SETUP.md` - API configuration guide

---

## 🎉 Ready to Test!

Everything is configured and ready. Just:

1. Start backend ✅
2. Start frontend ✅
3. Go to http://localhost:5173
4. Click "Get Started"
5. Follow the 4 steps
6. Create account
7. See your personalized roadmap!

---

## 📞 Quick Reference

```bash
# Start backend
cd backend && python app/main.py

# Start frontend
cd frontend && npm run dev

# Access signup
http://localhost:5173/signup

# Check if running
curl http://localhost:8000/health

# View database
sqlite3 backend/mentora.db

# Check logs
# Look for "Generated roadmap" or errors
```

---

**Everything is ready! Start testing now! 🚀**
