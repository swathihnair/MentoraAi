# How to Find Your Anon Key in Supabase

## Step-by-Step Visual Guide

### Step 1: Go to Supabase Dashboard
1. **Open**: https://app.supabase.com
2. **Login** with your account (if not already logged in)

### Step 2: Select Your Project
1. **Look at the top left**
2. **You should see**: "mentora4's Org" and "mentora4's Project"
3. **Click on**: "mentora4's Project" (or your project name)
4. **Now you're in the project dashboard**

### Step 3: Go to Settings
1. **Look at the LEFT SIDEBAR** (vertical menu on the left side)
2. **Scroll down** to find "Settings"
3. **Click on**: "Settings" (it's usually near the bottom)

**Screenshot location**:
```
Left Sidebar:
├── Dashboard
├── SQL Editor
├── Table Editor
├── Authentication
├── Storage
├── Realtime
├── Database
├── Webhooks
└── Settings ← CLICK HERE
```

### Step 4: Open API Settings
1. **After clicking Settings**, you're in Settings page
2. **Look for the LEFT SUB-MENU** (under Settings)
3. **Click on**: "API" 
   - You might see: Configuration, API, Postgres, Logs, etc.
   - Click: **API**

**Location**:
```
Settings Sub-Menu:
├── Configuration
├── API ← CLICK HERE
├── Postgres
├── Logs
└── ...
```

### Step 5: Find the Anon Key
1. **You're now on the API page**
2. **Look for section**: "Project API Keys"
3. **You should see TWO keys listed**:
   - anon (public)
   - service_role (secret)

**You want the ANON key** (not service_role)

### Step 6: Copy the Anon Key
1. **Find**: The row that says "anon (public)"
2. **Look to the right of it**: There's a blue key icon and long text
3. **Click the COPY ICON** (usually a copy/clipboard icon on the right)
4. **Or manually select and copy** the long text

**The key looks like**:
```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InRjcWl0b21tb3F4bWxtc2lhcnV5Iiwicm9sZSI6ImFub24iLCJpYXQiOjE2OTI1Njc4MDAsImV4cCI6MTcwODExOTgwMH0.zzzzzzzzzzzzzzzzzzzzzz
```

---

## ✅ Quick Checklist

- [ ] Logged into https://app.supabase.com
- [ ] Selected your project (mentora4's Project)
- [ ] Clicked Settings in left sidebar
- [ ] Clicked API in sub-menu
- [ ] Found "Project API Keys" section
- [ ] Located "anon (public)" key
- [ ] Copied the key

---

## 📋 What You'll Get

**Anon Key** (safe for browser):
```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Secret Key** (DO NOT USE in browser):
```
sb_secret_IRuxOxUcEZ51_4URBgpLvQ_D8v2ZQLM
```

---

## 🔄 After You Copy the Key

1. **Open**: `d:\mentora\MentoraAi\frontend\.env`
2. **Replace this line**:
   ```
   VITE_SUPABASE_ANON_KEY=sb_secret_IRuxOxUcEZ51_4URBgpLvQ_D8v2ZQLM
   ```
   
3. **With this**:
   ```
   VITE_SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
   ```
   (Paste your actual anon key)

4. **Save the file** (Ctrl+S)

5. **Restart frontend**:
   ```bash
   cd frontend
   npm run dev
   ```

6. **Try signup again** ✅

---

## 🆘 Still Can't Find It?

### If you don't see "Settings" in sidebar:
- **Scroll down** in the left sidebar
- It might be below other menu items
- Look for a gear icon ⚙️

### If you don't see "API" under Settings:
- Make sure you're in Settings
- Look for sub-tabs at the top or left
- It should say "Configuration" or "API"

### If you can't find any of these:
**Try this URL directly**:
```
https://app.supabase.com/project/tcqitommoqxmlmsiaruy/settings/api
```

Replace `tcqitommoqxmlmsiaruy` with your project ID if different.

---

## 🎯 Final Result

Your `frontend/.env` should look like:

```env
VITE_API_URL=http://localhost:8000
VITE_SUPABASE_URL=https://tcqitommoqxmlmsiaruy.supabase.co
VITE_SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InRjcWl0b21tb3F4bWxtc2lhcnV5Iiwicm9sZSI6ImFub24iLCJpYXQiOjE2OTI1Njc4MDAsImV4cCI6MTcwODExOTgwMH0.zzzzzzzzzzzzzzzzzzzzzz
```

---

## ✨ Key Differences

| Type | Starts With | Use In |
|------|------------|--------|
| **Anon (Public)** | `eyJhbGc...` | ✅ Browser (safe) |
| **Secret** | `sb_secret_` | ❌ Backend only |

---

**Tell me once you have the anon key and I'll help you update the file!** 🚀
