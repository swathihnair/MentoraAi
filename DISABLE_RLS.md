# Disable Row Level Security (RLS) for Testing

The issue is likely that RLS (Row Level Security) policies are blocking inserts from the browser.

## Quick Fix: Disable RLS

1. **Go to**: https://app.supabase.com
2. **Click**: "Table Editor"
3. **Right-click on** "student_signups" table
4. **Click**: "Edit table"
5. **Look for**: "RLS enabled" toggle or "Security" section
6. **Click to disable** RLS
7. **Or use SQL**:

```sql
ALTER TABLE student_signups DISABLE ROW LEVEL SECURITY;
```

## If Using SQL:

1. Go to: SQL Editor
2. Create new query
3. Paste:
   ```sql
   ALTER TABLE student_signups DISABLE ROW LEVEL SECURITY;
   ```
4. Click: "Run"

## Then Test Again:

1. Go to: http://localhost:5173/signup
2. Submit form
3. Check Supabase table

This time it should work!
