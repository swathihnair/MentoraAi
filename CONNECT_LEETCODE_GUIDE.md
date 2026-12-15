# 🔗 How to Connect Your LeetCode Account

## ✅ Step 1: Make Your LeetCode Profile Public

### On LeetCode Website:
1. Go to: https://leetcode.com/settings/profile
2. Look for "Profile Settings"
3. Find "Profile Public" option
4. Toggle it **ON** (must be public, not private)
5. Click **Save**

### Verification:
- Visit: `https://leetcode.com/{your_username}` in incognito mode
- If page loads, it's public ✅
- If access denied, it's private ❌

---

## ✅ Step 2: Connect in Mentora App

### In Your Browser:
1. Go to: http://localhost:5173
2. Sign in (or sign up if new)
3. Go to: **Coding Workspace** (blue button)
4. Find: **Connect LeetCode** section (blue panel with 🔗 icon)

### Enter Your Username:
1. Click input field that says: "Enter your LeetCode username"
2. Type your LeetCode username exactly as it appears on LeetCode
3. **Important:** Must be your actual username, not email or full name

### Examples:
```
✅ Correct username:
   "tourist"
   "swathi9633"
   "john_doe123"

❌ Wrong:
   "swathi9633@gmail.com" (this is email)
   "John Doe" (this is full name)
```

### Click Connect:
1. Click **[✓ Connect Account]** button
2. Wait 2-3 seconds for verification
3. If successful, see green checkmark and your stats

---

## 🎯 If Connection Fails

### Error: "Profile not found"
**Reason:** Username doesn't exist or is private
**Fix:**
1. Double-check username spelling
2. Make sure profile is **PUBLIC** on LeetCode
3. Try visiting: https://leetcode.com/{username} to verify

### Error: "LeetCode API error"
**Reason:** Could be network or LeetCode API issue
**Fix:**
1. Wait 1-2 minutes
2. Try connecting again
3. Check LeetCode website is working

### No Error But Status Shows "Not Connected"
**Reason:** Connection might not have completed
**Fix:**
1. Refresh page (Ctrl+F5)
2. Try connecting again
3. Check browser console (F12) for errors

---

## ✅ After Connecting Successfully

You should see:
```
Connected ✅

Your LeetCode Stats:
  @swathi9633
  
  Total Solved: 150
  Acceptance: 42.5%
  Easy: 60
  Medium: 70
  Hard: 20
  
[📊 Analyze Profile] [🔄 Sync] [🗑️ Disconnect]
```

---

## 🎨 Now View Your Analysis

### Go to Analysis Tab:
1. Click **Analysis** tab (now has your data!)
2. See your personalized analysis
3. 60-day study plan with your stats
4. Recommendations based on your profile

### What You'll See:
```
AI Analysis - [Your Skill Level]

Skill Score: [Your Score]/100
Next Goal: [Recommended career level]
Problems: [Suggested number to solve]
Daily Target: [Problems/day]

✅ Your Strengths
• Based on your stats

⚠️ Areas to Improve
• Topics you need to focus on
```

---

## 🔄 Updating Your Data

### Sync Your Profile:
1. In "Connect LeetCode" panel
2. Click **[🔄 Sync]** button
3. Updates your stats from LeetCode
4. Analysis updates automatically

### Why Sync?
- Your LeetCode stats change as you solve problems
- Syncing gets latest data
- Analysis updates based on new stats

---

## 🚀 Disconnect (If Needed)

### To Remove Connection:
1. In "Connect LeetCode" panel (after connected)
2. Click **[🗑️ Disconnect]** button
3. Confirm deletion
4. Connection removed
5. Back to demo analysis

---

## 📱 Mobile/Different Devices

### Note:
- Each device needs LeetCode connection
- But all share same account
- If you connect on phone, it shows on desktop
- Synced automatically

---

## 🧪 Testing Your Connection

### After Connecting:

**Test 1:** Go to Analysis Tab
- Should show YOUR stats (not demo)
- Based on YOUR problems solved
- Personalized to YOU

**Test 2:** Click Study Plan Tab
- Should show YOUR 60-day plan
- Based on YOUR skill level
- Personalized recommendations

**Test 3:** Check Backend
```
Backend logs should show:
"GET /api/v1/leetcode/profile-analysis HTTP/1.1" 200 OK
"Analyzing LeetCode profile for user ..."
```

---

## 🎯 Perfect! Now What?

After connecting LeetCode successfully:

1. **View Your Analysis**
   - Go to Analysis Tab
   - See your skill assessment
   - See weak areas to focus on

2. **Follow Your Roadmap**
   - Go to Study Plan Tab
   - See 60-day personalized plan
   - Daily tasks and topics

3. **Track Progress**
   - Solve recommended problems
   - Sync periodically to update stats
   - Watch your analysis improve

4. **Keep Learning**
   - Follow daily recommendations
   - Focus on weak areas
   - Track improvements over time

---

## 📋 Troubleshooting Checklist

- [ ] LeetCode profile is PUBLIC (not private)
- [ ] Username is correct (copied exactly)
- [ ] Website https://leetcode.com/{username} loads
- [ ] Backend is running (shows 200 OK in logs)
- [ ] Browser console (F12) shows no errors
- [ ] Tried refreshing page (Ctrl+F5)
- [ ] Waited 2-3 seconds for connection

---

## 🎉 Success!

Your LeetCode account is now connected to Mentora! 

You can now:
✅ See your LeetCode profile analysis  
✅ Get personalized study plans  
✅ Track your progress  
✅ Follow daily recommendations  
✅ Improve your coding skills  

---

## 📞 Still Having Issues?

1. **Check LeetCode Settings:** Profile must be PUBLIC
2. **Check Username:** Use exact LeetCode username
3. **Check Browser Console (F12):** Look for error messages
4. **Check Backend Logs:** Look for 200 OK responses
5. **Refresh Page:** Try Ctrl+F5 hard refresh
6. **Try Different Username:** Double-check spelling

---

**Happy Coding! 🚀**

Your personalized Groq-powered analysis is ready to help you level up!
