# Supabase Network Connection Issue

## The Problem

Your machine **cannot reach Supabase servers** on the internet.

**Error:** Connection timeout to `tcqitommoqxmlmsiaruy.supabase.co:6543`

This is a **network/firewall issue**, not a configuration issue.

---

## Why This Happens

Possible reasons:
1. **Firewall blocking outbound connections** to Supabase
2. **Corporate/ISP proxy** that blocks external database connections
3. **VPN issues** - if you're using VPN, it might not allow database connections
4. **Network security policies** - your network blocks port 6543
5. **Machine behind NAT/firewall** that blocks outbound PostgreSQL

---

## Solutions

### Solution 1: Use VPN (If Available)
If your organization requires VPN:
1. Connect to your organization's VPN
2. Try connecting to Supabase again

### Solution 2: Check Firewall Settings
Windows Firewall might be blocking:
1. Open Windows Defender Firewall
2. Click "Allow an app through firewall"
3. Check if Python is allowed for outbound connections
4. If not, add it

### Solution 3: Use Supabase Local Development
If you can't connect to cloud Supabase, use local:

```bash
# Install Supabase CLI
npm install -g supabase

# Start local Supabase (requires Docker)
supabase start

# This creates a local PostgreSQL database
```

### Solution 4: Use SSH Tunnel (Advanced)
If you have SSH access to a machine that can reach Supabase:
```bash
# Create SSH tunnel
ssh -L 5432:tcqitommoqxmlmsiaruy.supabase.co:5432 user@your-server.com

# Then connect to localhost:5432
```

### Solution 5: Work with IT/Network Team
If this is a corporate network:
- Contact IT to whitelist Supabase domain/ports
- Ask about proxy configuration needed
- Request direct access to external databases

---

## Check Your Network

### Test Connection to Supabase
```powershell
# PowerShell
Test-NetConnection -ComputerName "tcqitommoqxmlmsiaruy.supabase.co" -Port 5432

# Or test port 6543 (connection pooler)
Test-NetConnection -ComputerName "tcqitommoqxmlmsiaruy.supabase.co" -Port 6543
```

Both will hang/timeout if firewall is blocking.

### Test Internet Connection
```powershell
# Check if you have internet access
ping google.com

# Check specific domain
ping tcqitommoqxmlmsiaruy.supabase.co
```

---

## Current Situation

**Supabase Credentials:** ✅ You have them (in `.env`)  
**Configuration:** ✅ Properly set up  
**Network Access:** ❌ Blocked/unavailable  

**Result:** Cannot connect to Supabase

---

## Workaround: Use SQLite For Now

Since Supabase is unreachable, options:

### Option A: Continue with SQLite
```python
# In backend/app/core/config.py
DATABASE_URL = "sqlite:///./mentora.db"
```
- ✅ Works immediately
- ✅ All data saved locally
- ⚠️ Not cloud-based

### Option B: Wait for Network Access
Once you have:
- VPN connected, OR
- Firewall rules updated, OR
- Network access granted

Then uncomment Supabase in config and restart backend.

### Option C: Try Supabase Local
```bash
supabase start  # Requires Docker
```
Gives you PostgreSQL locally that you can use to test.

---

## Steps to Try Now

1. **Check if you're behind a corporate firewall**
   - Are you at work? Do you need VPN?
   - Ask IT if Supabase is blocked

2. **Try connecting with VPN if available**
   - If you have VPN, turn it on
   - Try again

3. **If network is not the issue:**
   - Your Supabase account might be suspended
   - Your credentials might be wrong
   - Supabase servers might be down

4. **Contact Supabase Support:**
   - If all else fails, they can help debug

---

## For Right Now

I can:

### Option 1: Keep SQLite Running
Backend works with SQLite (no network needed)
- Just want to test? Use SQLite
- Later switch to Supabase when network is fixed

### Option 2: Set Up Supabase Locally
If you have Docker:
```bash
supabase start
```
Creates local PostgreSQL that works like Supabase

### Option 3: Wait for Network Access
If this is temporary:
- Once firewall is fixed, restart backend
- Supabase code is already configured
- Just needs network to work

---

## What Would You Like To Do?

1. ✅ **Use SQLite for now** (works immediately)
2. 🐳 **Set up Supabase locally** (needs Docker)
3. ⏳ **Wait and fix network** (then enable Supabase)
4. 🔧 **Try another solution** (you have another way?)

Let me know and I'll help!
