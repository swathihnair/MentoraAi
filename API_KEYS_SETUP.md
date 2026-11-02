# 🔑 API Keys Setup Guide for Mentora AI

## ✅ What's Already Working (No API Keys Needed)

Your app will work **RIGHT NOW** for these features:
- ✅ User Authentication (Sign up, Sign in, Sign out)
- ✅ Profile Management
- ✅ Dashboard
- ✅ Navigation
- ✅ Onboarding

## 🚀 To Get Started Immediately

### Minimum Required (Already Configured!)

1. **SECRET_KEY** - ✅ Already set in .env
   - Used for JWT token encryption
   - Current value is fine for development

2. **DATABASE_URL** - ✅ Already set to SQLite
   - No PostgreSQL installation needed
   - Will create `mentora.db` automatically

**You can start the backend NOW without any API keys!**

```cmd
cd backend
venv\Scripts\activate
alembic upgrade head
uvicorn app.main:app --reload
```

## 🤖 Optional: AI Features (Not Yet Implemented)

These API keys are for **future AI features** that aren't built yet:

### 1. OpenAI API Key (For AI Tutor Module)
**Status**: 🚧 Not implemented yet

**What it will enable** (in the future):
- AI Tutor conversations
- Smart explanations
- Content summarization
- Quiz generation
- Document analysis

**How to get it**:
1. Visit: https://platform.openai.com/api-keys
2. Sign up/Sign in
3. Create a new API key
4. Copy and paste in .env:
   ```
   OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxxxxxx
   ```

**Cost**: Pay-as-you-go (typically $5-20/month for moderate use)

### 2. Anthropic API Key (Alternative to OpenAI)
**Status**: 🚧 Not implemented yet

**What it will enable**:
- Same as OpenAI but using Claude AI
- Better for longer conversations
- Alternative if you prefer Anthropic

**How to get it**:
1. Visit: https://console.anthropic.com/
2. Sign up and verify
3. Create API key
4. Update .env:
   ```
   AI_PROVIDER=anthropic
   ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxxxxxxxxxx
   ```

**Cost**: Pay-as-you-go pricing

### 3. Supabase (Optional Cloud Database)
**Status**: ⚪ Optional, not required

**What it enables**:
- Cloud PostgreSQL database
- File storage for documents
- Managed authentication (alternative)

**How to get it**:
1. Visit: https://supabase.com
2. Create a free project
3. Get credentials from Settings > API
4. Update .env:
   ```
   SUPABASE_URL=https://xxxxx.supabase.co
   SUPABASE_KEY=your-anon-key
   DATABASE_URL=postgresql://postgres:password@db.xxxxx.supabase.co:5432/postgres
   ```

**Cost**: Free tier available (500MB storage, 50MB file uploads)

### 4. GitHub API Token (For Career Module)
**Status**: 🚧 Not implemented yet

**What it will enable**:
- Analyze GitHub profile
- Fetch repositories
- Track coding activity

**How to get it**:
1. Visit: https://github.com/settings/tokens
2. Generate new token (classic)
3. Select scopes: `read:user`, `repo`
4. Update .env:
   ```
   GITHUB_API_TOKEN=ghp_xxxxxxxxxxxxxxxxxxxxx
   ```

**Cost**: Free

## 📋 Complete .env Configuration

### For Basic Testing (Works Now!)
```env
# Database
DATABASE_URL=sqlite:///./mentora.db

# Backend
SECRET_KEY=mentora-ai-super-secret-key-2024-change-in-production
DEBUG=True

# CORS
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

### For AI Features (Future)
```env
# AI Provider (Choose one)
AI_PROVIDER=openai
OPENAI_API_KEY=sk-proj-your-actual-key-here

# OR use Anthropic
# AI_PROVIDER=anthropic
# ANTHROPIC_API_KEY=sk-ant-your-actual-key-here
```

### For Full Production Setup (Optional)
```env
# Cloud Database
SUPABASE_URL=https://xxxxx.supabase.co
SUPABASE_KEY=your-supabase-anon-key

# GitHub Integration
GITHUB_API_TOKEN=ghp_your-github-token

# Production Settings
DEBUG=False
SECRET_KEY=generate-strong-random-key-for-production
```

## 💡 Recommendations

### Start Now (No API Keys)
1. ✅ Keep current .env as is
2. ✅ Start backend with SQLite
3. ✅ Test authentication and navigation
4. ✅ Explore the comic-book UI

### Add Later (When Needed)
1. 🤖 Get OpenAI key when implementing AI Tutor
2. 🤖 Get Anthropic key if you prefer Claude
3. ☁️ Set up Supabase if you want cloud hosting
4. 💻 Get GitHub token when building Career module

## 🔒 Security Best Practices

1. **Never commit .env to Git**
   - ✅ Already in .gitignore
   - ❌ Never share API keys publicly

2. **Use different keys for development/production**
   - Development: Test keys with rate limits
   - Production: Separate keys with monitoring

3. **Rotate keys regularly**
   - Change keys every 3-6 months
   - Immediately rotate if exposed

4. **Set spending limits**
   - OpenAI: Set monthly budget caps
   - Monitor usage regularly

## 🎯 Priority Order

### Week 1 (Now)
- ✅ None needed! Use current .env

### Week 2-3 (After implementing AI Tutor)
- 🔑 OpenAI or Anthropic API key

### Month 2+ (Scaling up)
- ☁️ Supabase for cloud deployment
- 💻 GitHub token for career features

## 💰 Cost Estimate

**Free Tier (Now)**:
- Everything works locally: $0/month
- SQLite database: $0
- No AI calls: $0

**Light Usage (With AI)**:
- OpenAI API: $5-10/month
- Or Anthropic: $5-10/month
- Supabase Free: $0
- Total: ~$10/month

**Medium Usage**:
- OpenAI API: $20-50/month
- Supabase Free: $0
- GitHub: Free
- Total: ~$30/month

## ❓ FAQ

**Q: Do I need API keys to test the app?**
A: No! The app works without any AI API keys for authentication, navigation, and basic features.

**Q: Which AI provider should I choose?**
A: 
- OpenAI (GPT-4): Better for code, well-documented
- Anthropic (Claude): Better for long conversations, more nuanced

**Q: Can I use the app for free?**
A: Yes! Everything except AI features works without any API keys or costs.

**Q: When do I actually need API keys?**
A: Only when you implement and want to test:
- AI Tutor conversations
- Document summarization
- Quiz generation
- Resume analysis

**Q: What if I don't want to pay for APIs?**
A: You can build and test the entire UI, authentication, database, and feature structure without them. Add AI later when ready.

## 🚀 Your Current Status

**Right Now**:
```
✅ Frontend: Running on http://localhost:5173
✅ .env: Configured for local development
✅ Database: SQLite (no installation needed)
✅ API Keys: None required yet!
```

**Next Step**:
```cmd
# Open a new terminal
cd backend
venv\Scripts\activate

# Wait for pip to finish (may already be done)
# Then run:
alembic upgrade head
uvicorn app.main:app --reload
```

**Then visit**: http://localhost:5173 and create your first account!

---

**Summary**: You can run the **entire app right now** without any API keys! 🎉
