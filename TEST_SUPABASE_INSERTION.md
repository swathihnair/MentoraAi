# Test Supabase Insertion

## Method 1: Using API Docs (Easiest)

1. **Go to**: http://localhost:8000/docs
2. **Find**: `/api/v1/students/student-signup` 
3. **Click**: Try it out
4. **Fill in**:
```json
{
  "student_id": "TEST001",
  "email": "test@example.com",
  "full_name": "Test User",
  "dream_role": "software-engineer",
  "additional_info": {
    "university": "Test University",
    "batch": 2024
  }
}
```
5. **Click**: Execute
6. **Check**: Supabase Table Editor for the new record

## Method 2: Using cURL

```bash
curl -X POST "http://localhost:8000/api/v1/students/student-signup" \
  -H "Content-Type: application/json" \
  -d '{
    "student_id": "TEST001",
    "email": "test@example.com",
    "full_name": "Test User",
    "dream_role": "software-engineer"
  }'
```

## Method 3: Using TypeScript/Frontend

```typescript
import { createStudentSignup } from '@/services/studentSignupService'

const result = await createStudentSignup({
  student_id: 'TEST001',
  email: 'test@example.com',
  full_name: 'Test User',
  dream_role: 'software-engineer'
})

console.log(result)
```

## Verify in Supabase

1. Go to Supabase Dashboard
2. Click "Table Editor"
3. Select "student_signups" table
4. You should see your test record!

## Troubleshooting

### "Module import error"
- Backend might need restart
- Check if services are properly imported

### "Connection refused"
- Verify Supabase URL and Key in .env
- Check internet connection

### "Table not found"
- Make sure you created the table (check SUPABASE_TABLE_SETUP.md)

### Empty response
- Check API Docs show successful response
- Look at backend terminal for errors

## Next: Integrate with Signup Form

Once this works, the signup form will automatically:
1. Call your API endpoint
2. Store data to Supabase
3. Create user in SQLite
4. Redirect to dashboard
