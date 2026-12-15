# 🎓 Enhanced Signup System with AI Agent Integration

## Overview

The signup system has been completely redesigned to capture critical user information and automatically generate personalized learning roadmaps using AI.

**Features:**
- ✅ 4-step guided signup process
- ✅ Student ID/Roll Number capture
- ✅ Dream role selection (8 career paths)
- ✅ LeetCode profile verification
- ✅ Automatic roadmap generation with Grok AI
- ✅ Profile analysis and skill assessment
- ✅ Personalized learning recommendations

---

## 🔄 Signup Flow

### Step 1: Basic Information
**Collects:**
- Full Name
- Student ID / Roll Number (unique identifier)
- Email Address
- Password (6+ characters)

**Validation:**
- All fields required
- Student ID must be unique
- Password minimum 6 characters
- Email format validation

**Backend:**
- Creates User record with student_id field
- Hashes password securely

### Step 2: Dream Role Selection
**Options (8 Career Paths):**
1. 💻 **Software Engineer** - Build applications and systems
2. 🚀 **FAANG Engineer** - Work at top tech companies
3. ⚙️ **Backend Developer** - Build scalable APIs and services
4. 🌐 **Full Stack Developer** - Master frontend and backend
5. 📊 **Data Engineer** - Work with big data
6. 🤖 **AI/ML Engineer** - Build intelligent systems
7. 🔧 **DevOps Engineer** - Manage infrastructure
8. 🎯 **Other** - Custom goal

**What Happens:**
- Selected dream role stored in StudentProfile
- Triggers AI roadmap generation with that goal
- If no LeetCode profile: uses template roadmap for the role
- If LeetCode connected: AI customizes based on current level

**Default:**
- If not selected: defaults to "Software Engineer"

### Step 3: LeetCode Connection (Optional)
**Features:**
- LeetCode username input
- Real-time profile verification
- Public profile required (privacy respected)
- Shows connected status

**What We Fetch:**
- Total problems solved
- Easy/Medium/Hard breakdown
- Acceptance rate
- Languages used
- Global ranking
- Submission history

**What We Don't:**
- Never ask for password
- Never store credentials
- Only read public data
- No tracking of private activities

**Backend Integration:**
- Calls LeetCodeService.get_user_profile()
- Validates username format
- Fetches from LeetCode GraphQL API
- Stores username in StudentProfile.leetcode_username

### Step 4: Review & Complete
**Shows:**
- Summary of all entered information
- Selected dream role with icon
- LeetCode profile status (if connected)
- Terms of service notice

**On Completion:**
- User account created
- Student profile initialized
- Roadmap automatically generated (backend task)
- User redirected to dashboard

---

## 🤖 AI Agent Integration (Grok API)

### Automatic Roadmap Generation

**Triggered During Signup:**
```python
# Backend automatically calls:
_generate_initial_roadmap_for_user(user.id, dream_role, db)
```

**What Grok AI Does:**
1. **Analyzes** dream role and current skill level
2. **Generates** 4-phase detailed roadmap
3. **Recommends** specific topics to master
4. **Suggests** LeetCode problems per phase
5. **Creates** project milestones
6. **Estimates** time per phase

**AI Prompt Includes:**
- Dream role/career goal
- LeetCode username (if connected)
- Current problem-solving stats
- Skill assessment (beginner/intermediate/advanced)

**Output Structure:**
```json
{
  "title": "Personalized Roadmap",
  "description": "Customized path to your goal",
  "phases": [
    {
      "number": 1,
      "title": "Phase Title",
      "duration_weeks": 4,
      "topics": ["Topic1", "Topic2"],
      "problems_count": 25,
      "problems": ["specific-problem-slugs"],
      "projects": ["Build X"],
      "checkpoints": ["Checkpoint description"]
    }
  ],
  "total_weeks": 16,
  "estimated_hours_per_week": 15
}
```

### Fallback Behavior

If Grok AI is unavailable:
- Uses template roadmaps (pre-built for each role)
- Still fully functional
- User gets professional roadmap
- Can be enhanced with AI later

---

## 📊 Database Schema

### Users Table (Enhanced)
```python
class User(Base):
    __tablename__ = "users"
    
    id = Column(UUID, primary_key=True)
    email = Column(String, unique=True)
    hashed_password = Column(String)
    full_name = Column(String)
    student_id = Column(String, unique=True)  # NEW: Unique student identifier
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=utcnow)
    updated_at = Column(DateTime, default=utcnow)
```

### StudentProfile Table (Updated)
```python
class StudentProfile(Base):
    __tablename__ = "student_profiles"
    
    id = Column(UUID, primary_key=True)
    user_id = Column(UUID, ForeignKey("users.id"), unique=True)
    dream_role = Column(String, default="software-engineer")  # Career goal
    leetcode_username = Column(String)  # Connected account
    # ... other fields
```

### Schemas Updated
```python
class UserCreate(BaseModel):
    email: EmailStr
    full_name: str
    password: str
    student_id: Optional[str] = None  # NEW
    dream_role: Optional[str] = "software-engineer"
    leetcode_username: Optional[str] = None
```

---

## 🔌 API Endpoints

### POST /api/v1/auth/signup
**Request:**
```json
{
  "email": "student@university.edu",
  "full_name": "John Doe",
  "student_id": "CSE2024001",
  "password": "SecurePassword123",
  "dream_role": "faang-engineer",
  "leetcode_username": "john_doe"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "user": {
    "id": "uuid-string",
    "email": "student@university.edu",
    "full_name": "John Doe",
    "is_active": true,
    "is_verified": false
  }
}
```

**What Happens in Backend:**
1. ✅ Validates all fields
2. ✅ Checks email uniqueness
3. ✅ Checks student_id uniqueness
4. ✅ Creates User with student_id
5. ✅ Creates StudentProfile with dream_role and leetcode_username
6. ✅ **Triggers AI Roadmap Generation** (async task)
7. ✅ Returns auth token
8. ✅ User can immediately access dashboard

**Async (Background):**
- Generates AI roadmap
- Analyzes LeetCode profile (if connected)
- Creates initial learning plan
- Saves to database

---

## 🎯 Frontend Implementation

### SignUpEnhanced Component
**Location:** `frontend/src/pages/SignUpEnhanced.tsx`

**Features:**
- Multi-step form with progress bar
- Real-time validation
- LeetCode verification button
- Review before submission
- Error handling

**State Management:**
```typescript
interface SignUpData {
  email: string
  fullName: string
  studentId: string  // NEW
  password: string
  dreamRole: string
  leetcodeUsername: string
}
```

**Step Validation:**
```typescript
// Step 1: Basic Information
- fullName.trim() required
- studentId.trim() required  // NEW
- email.trim() required
- password.length >= 6

// Step 2: Dream Role
- Always valid (has default)

// Step 3: LeetCode (Optional)
- If provided: must be verified
- Calls: GET /api/v1/leetcode/test/{username}

// Step 4: Review
- Shows summary
- Ready for submission
```

### App Routing
```typescript
// Updated in App.tsx
<Route 
  path="/signup" 
  element={!user ? <SignUpEnhanced /> : <Navigate to="/dashboard" />} 
/>
```

---

## 🚀 Usage Flow

### 1. User Visits Landing Page
```
Landing → Sees "Get Started" Button → Clicks it
```

### 2. Signup Page Loads (SignUpEnhanced)
```
Step 1: Enter basic info
  ↓
Step 2: Select dream role
  ↓
Step 3: Optional: Connect LeetCode
  ↓
Step 4: Review everything
  ↓
Click "Create Account"
```

### 3. Backend Processing
```
Validate Credentials
  ↓
Create User (with student_id)
  ↓
Create StudentProfile (dream_role, leetcode_username)
  ↓
Queue: Generate AI Roadmap ← GROK API
  ↓
Return Token & Redirect to Dashboard
```

### 4. Background Tasks
```
Fetch LeetCode Profile (if username provided)
  ↓
Analyze Current Skill Level
  ↓
Generate Personalized Roadmap (using Grok AI)
  ↓
Save Roadmap to Database
  ↓
Send Welcome Email (optional)
  ↓
Notify User: "Your roadmap is ready!"
```

### 5. User Sees Dashboard
```
Dashboard loads
  ↓
Shows personalized greeting with dream role
  ↓
Displays auto-generated roadmap
  ↓
Shows LeetCode profile stats (if connected)
  ↓
"Let's Start Learning" action button
```

---

## 📋 Checklist for Implementation

### Backend ✅
- [x] Update User model with student_id field
- [x] Update UserCreate schema with student_id
- [x] Update signup endpoint to handle student_id
- [x] Add student_id uniqueness validation
- [x] Create AIAgentService for Grok integration
- [x] Add GROK_API_KEY to .env

### Frontend ✅
- [x] Update SignUpEnhanced component
- [x] Add studentId to SignUpData interface
- [x] Add validation for student_id
- [x] Update review step to show student_id
- [x] Update AuthContext to pass student_id
- [x] Update API service to accept student_id

### Integration ✅
- [x] Update signup handler in AuthContext
- [x] Update API client to send student_id
- [x] Verify backend imports work
- [x] Verify frontend builds without errors

### Testing 🔄
- [ ] Manual signup test with all fields
- [ ] Verify student_id uniqueness
- [ ] Test LeetCode verification
- [ ] Verify roadmap generation
- [ ] Check database entries
- [ ] Test with AI disabled
- [ ] Test with AI enabled

### Deployment 📦
- [ ] Run migrations if needed
- [ ] Add GROK_API_KEY to production .env
- [ ] Deploy backend changes
- [ ] Deploy frontend changes
- [ ] Monitor signup flow
- [ ] Verify roadmaps generating

---

## 🔒 Security & Privacy

### Data Protection
- Passwords hashed with bcrypt
- Student ID unique but not sensitive
- LeetCode username public by design
- No credential storage
- CORS protected API

### Privacy Considerations
- LeetCode profile must be public
- Only read-only data access
- No token storage on LeetCode
- User can disconnect anytime
- Data encrypted in transit (HTTPS)

### Validation
- Email format validated
- Student ID format flexible (supports various formats)
- Password strength enforced (6+ chars)
- LeetCode profile verified against real API

---

## 🛠️ Configuration

### Environment Variables (.env)
```bash
# Grok AI Integration
GROK_API_KEY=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

# Database
DATABASE_URL=sqlite:///./mentora.db

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
SECRET_KEY=mentora-ai-super-secret-key-2024-change-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=10080

# CORS
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

### How to Update
1. Add GROK_API_KEY to `backend/.env`
2. Restart backend server
3. Grok features automatically enabled

---

## 🎓 Example Scenarios

### Scenario 1: Beginner Joining for FAANG
```
Name: Priya Singh
Student ID: CSE2024045
Email: priya@university.edu
Dream Role: FAANG Engineer
LeetCode: Not yet

Result:
- Receives "FAANG Interview Prep" roadmap
- 4-phase plan: 8 weeks, 20 hrs/week
- Phase 1: Interview Essentials (Arrays, Strings, Hash Maps)
- Personalized timeline from Grok AI
```

### Scenario 2: Intermediate Looking to Upskill
```
Name: Raj Patel
Student ID: CSE2024032
Email: raj@university.edu
Dream Role: Backend Developer
LeetCode: raj_patel (87 problems solved)

Result:
- AI analyzes 87 problems solved
- Skips beginner phases
- Focuses on advanced backend concepts
- Recommends specific hard problems
- 3-month plan customized to current level
```

### Scenario 3: Undecided Student
```
Name: Ananya Kumar
Student ID: CSE2024067
Email: ananya@university.edu
Dream Role: Other / Not Selected
LeetCode: Not connected

Result:
- Defaults to Software Engineer roadmap
- 10-week foundation building plan
- Can change goal anytime
- Roadmap updates automatically
```

---

## 📚 Documentation

- **[COMPLETE_IMPLEMENTATION_SUMMARY.md](COMPLETE_IMPLEMENTATION_SUMMARY.md)** - Full system overview
- **[ANALYSIS_TAB_FIX.md](ANALYSIS_TAB_FIX.md)** - LeetCode analysis integration
- **[API_KEYS_SETUP.md](API_KEYS_SETUP.md)** - Setup guide

---

## 🚀 Next Steps

1. **Test Signup Flow**
   - Create test account with all fields
   - Verify student_id uniqueness
   - Check LeetCode verification

2. **Monitor AI Roadmap Generation**
   - Watch logs for Grok API calls
   - Verify roadmaps save correctly
   - Test fallback for AI disabled

3. **User Feedback**
   - Collect feedback on signup experience
   - Optimize dream role options
   - Adjust roadmap templates if needed

4. **Scale to Production**
   - Load test signup endpoint
   - Monitor Grok API usage
   - Implement analytics tracking

---

## 📞 Support

For issues or questions:
1. Check `.env` file has GROK_API_KEY
2. Verify backend is running
3. Check database migrations
4. Review logs for errors
5. Test with curl or Postman

---

**Status:** ✅ Implementation Complete  
**Last Updated:** December 15, 2024  
**Version:** 1.0
