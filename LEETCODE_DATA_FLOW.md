# 🔗 LeetCode Data Fetching - Summary

## Quick Overview

```
User enters username → Frontend API call → Backend → LeetCode GraphQL API
                                            ↓
                                      Parse data
                                            ↓
                                      Store username
                                            ↓
                                      Generate roadmap
                                            ↓
                                      Display results
```

---

## Step-by-Step Process

### 1. User Input
**Where:** Signup page → Step 3 (LeetCode Verification)
```
User enters: "swathi9633"
Clicks: "Verify" button
```

### 2. Frontend Sends Request
**File:** `frontend/src/services/codingApi.ts`
```typescript
await codingApi.connectLeetCode(username)
// Sends: POST /api/v1/leetcode/connect-test?username=swathi9633
```

### 3. Backend Receives Request
**File:** `backend/app/api/v1/leetcode.py`
**Function:** `connect_leetcode_test(username: str)`
```python
# Validates username
# Calls LeetCodeService.get_user_profile(username)
```

### 4. Fetch from LeetCode
**File:** `backend/app/services/leetcode_service.py`
**Method:** `async def get_user_profile(username)`

**What it does:**
- Creates GraphQL query
- Sends POST to: `https://leetcode.com/graphql`
- Waits for response
- Parses JSON data

### 5. GraphQL Query Sent
```graphql
query getUserProfile($username: String!) {
  matchedUser(username: $username) {
    username
    profile { realName, userAvatar, countryName }
    submitStatsGlobal {
      acSubmissionNum { difficulty, count, submissions }
    }
    problemsSolvedBeatsStats { difficulty, percentage }
  }
}

Variables: { "username": "swathi9633" }
```

### 6. LeetCode Returns Data
```json
{
  "matchedUser": {
    "username": "swathi9633",
    "submitStatsGlobal": {
      "acSubmissionNum": [
        { "difficulty": "Easy", "count": 45 },
        { "difficulty": "Medium", "count": 35 },
        { "difficulty": "Hard", "count": 7 }
      ]
    },
    "problemsSolvedBeatsStats": [
      { "difficulty": "Easy", "percentage": 85.5 },
      { "difficulty": "Medium", "percentage": 48.2 },
      { "difficulty": "Hard", "percentage": 12.1 }
    ]
  }
}
```

### 7. Backend Processes Data
**Function:** `_parse_profile(matched_user, all_data)`

**Extracts:**
- Total problems solved: 87
- Easy: 45, Medium: 35, Hard: 7
- Acceptance rate: 48.5%
- Beats percentage per difficulty
- Real name, country, avatar

**Returns:**
```python
{
  "username": "swathi9633",
  "total_solved": 87,
  "easy_solved": 45,
  "medium_solved": 35,
  "hard_solved": 7,
  "acceptance_rate": 48.5,
  "beats": {
    "Easy": 85.5,
    "Medium": 48.2,
    "Hard": 12.1
  }
}
```

### 8. Backend Returns to Frontend
**Response:** 200 OK
```json
{
  "status": "connected",
  "username": "swathi9633",
  "platform": "leetcode",
  "profile_data": {
    "total_solved": 87,
    "easy_solved": 45,
    ...
  }
}
```

### 9. Frontend Shows Results
**Component:** `LeetCodeConnect.tsx`
**Display:**
```
✓ @swathi9633
✓ 87 Total Solved
  - Easy: 45
  - Medium: 35
  - Hard: 7
✓ 48.5% Acceptance Rate
✓ Beats: Easy 85.5%, Medium 48.2%, Hard 12.1%
✓ Green checkmark = Connected
```

### 10. Save to Database
**Table:** `student_profiles`
**Column:** `leetcode_username = "swathi9633"`

**During Signup:**
- Profile created with leetcode_username
- Roadmap generated based on stats
- Career analysis starts

---

## 🔑 Key Points

### Authentication
- ✅ No login required
- ✅ No credentials stored
- ✅ Public API
- ✅ Only public data

### Data Fetched
- ✅ Username
- ✅ Total problems solved
- ✅ Easy/Medium/Hard breakdown
- ✅ Acceptance rate
- ✅ Beats percentage
- ✅ Real name (if public)
- ✅ Country (if public)

### Data NOT Accessed
- ❌ Private problems
- ❌ Solution code
- ❌ Personal messages
- ❌ Email
- ❌ Phone
- ❌ Account credentials

---

## 🎯 Used For

1. **Roadmap Generation**
   - Skill level assessment
   - Difficulty adjustment
   - Timeline estimation

2. **Career Analysis**
   - Strength identification
   - Weakness detection
   - Recommendation creation

3. **Dashboard Display**
   - Profile stats
   - Progress tracking
   - Achievement display

---

## 🔄 Data Flow for Roadmap

```
LeetCode Stats
├─ Total: 87 problems
├─ Level: Intermediate
│
LeetCode + Dream Role
├─ Dream: Software Engineer
├─ Current: Intermediate
├─ Skill: Good foundation
│
AI Decision (Grok)
├─ Assessment: Ready for advanced topics
├─ Weak areas: Dynamic Programming, Graphs
├─ Recommend: Medium/Hard focus
│
Generate Roadmap
├─ Phase 1: Review medium patterns (2 weeks)
├─ Phase 2: Dynamic Programming deep dive (3 weeks)
├─ Phase 3: Graphs & Advanced (3 weeks)
└─ Phase 4: Interview prep (2 weeks)
```

---

## 📊 Database Storage

### During Signup
```sql
INSERT INTO student_profiles (
  user_id,
  leetcode_username,
  dream_role,
  ...
) VALUES (
  'user-id-123',
  'swathi9633',
  'software-engineer',
  ...
);
```

### Retrieved When Needed
```sql
SELECT leetcode_username FROM student_profiles
WHERE user_id = 'user-id-123';
-- Result: 'swathi9633'

-- Then fetch fresh data from LeetCode API
```

---

## 🚀 Real Example Flow

```
1. User: "I want to verify my LeetCode profile"
   Enter: swathi9633

2. Frontend: POST /api/v1/leetcode/connect-test?username=swathi9633

3. Backend: 
   - Validates format ✓
   - Calls LeetCodeService ✓
   - Sends GraphQL query ✓
   - Gets response ✓
   - Parses data ✓

4. LeetCode API:
   - Receives query ✓
   - Looks up swathi9633 ✓
   - Returns public data ✓

5. Backend returns:
   - Status: Connected
   - Data: 87 solved, 85.5% easy beats, etc.

6. Frontend shows:
   - Green checkmark ✓
   - Profile stats
   - Ready to continue

7. On signup:
   - Save leetcode_username
   - Generate roadmap
   - Create phases
   - Start analysis

8. User sees:
   - Dashboard
   - 4-phase roadmap
   - Personalized insights
```

---

## 🔍 Verification

**To verify LeetCode data is working:**

```bash
# Check database
cd backend
python view_database_simple.py

# Look for:
- Student Profile with leetcode_username = "swathi9633"
- Roadmap with 4 phases
- Phases with correct topics
```

**To test API directly:**

```bash
# GET test endpoint
curl "http://localhost:8000/api/v1/leetcode/test/swathi9633"

# Should return:
# { "status": "success", "username": "swathi9633", ... }
```

---

## 📝 Summary

✅ **LeetCode data is fetched on-demand** (not cached)
✅ **Public API** (no authentication required)
✅ **Only public profile data** (private data not accessed)
✅ **Used for roadmap generation** (AI makes decisions)
✅ **Stored minimally** (only username in DB)
✅ **Fetched fresh** (each time analysis is needed)

---

**Everything is working! Your LeetCode data is being fetched correctly!** 🎓
