# Student Signup with Supabase Integration

## Overview

The student signup system has been enhanced to store signup data in Supabase with the following architecture:

- **Primary Key**: `student_id` (TEXT)
- **Storage**: Supabase PostgreSQL (`student_signups` table)
- **Local Database**: SQLite user data in `users` table
- **Dual Storage**: Data is stored in both SQLite (for authentication) and Supabase (for extended profile)

## Table Schema

### Supabase `student_signups` Table

```sql
CREATE TABLE student_signups (
  student_id TEXT PRIMARY KEY,
  email TEXT UNIQUE NOT NULL,
  full_name TEXT NOT NULL,
  dream_role TEXT DEFAULT 'software-engineer',
  additional_info JSONB,
  status TEXT DEFAULT 'active',
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

### Column Details

| Column | Type | Constraints | Purpose |
|--------|------|-------------|---------|
| `student_id` | TEXT | PRIMARY KEY | Unique identifier for the student |
| `email` | TEXT | UNIQUE, NOT NULL | Student email address |
| `full_name` | TEXT | NOT NULL | Student's full name |
| `dream_role` | TEXT | DEFAULT 'software-engineer' | Career aspiration |
| `additional_info` | JSONB | nullable | Flexible extra data (phone, university, etc.) |
| `status` | TEXT | DEFAULT 'active' | Account status (active, inactive, suspended) |
| `created_at` | TIMESTAMP WITH TIME ZONE | DEFAULT NOW() | Creation timestamp |
| `updated_at` | TIMESTAMP WITH TIME ZONE | DEFAULT NOW() | Last update timestamp |

## Setup Steps

### 1. Create the Supabase Table

Follow the instructions in `SUPABASE_TABLE_SETUP.md` to create the table in your Supabase project.

**Quick SQL:**
```sql
CREATE TABLE IF NOT EXISTS student_signups (
  student_id TEXT PRIMARY KEY,
  email TEXT UNIQUE NOT NULL,
  full_name TEXT NOT NULL,
  dream_role TEXT DEFAULT 'software-engineer',
  additional_info JSONB,
  status TEXT DEFAULT 'active',
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_student_signups_email ON student_signups(email);
CREATE INDEX idx_student_signups_status ON student_signups(status);
```

### 2. Backend Integration

The signup endpoint has been updated to store data in both SQLite and Supabase.

**Location**: `backend/app/api/v1/auth.py`

**Key Changes**:
- Calls `StudentService.create_student_signup()` after user creation
- Stores student data in Supabase with additional info
- Maintains backward compatibility with SQLite

**Service**: `backend/app/services/student_service.py`

Methods available:
- `create_student_signup()` - Create new student record
- `get_student_signup()` - Retrieve by student_id
- `get_student_by_email()` - Retrieve by email
- `update_student_signup()` - Update record
- `delete_student_signup()` - Delete record
- `list_all_students()` - List with pagination
- `search_students()` - Search by field

### 3. Frontend Integration

**Service**: `frontend/src/services/studentSignupService.ts`

Functions available:
- `createStudentSignup()` - Create in Supabase
- `getStudentSignup()` - Get by student_id
- `getStudentByEmail()` - Get by email
- `updateStudentSignup()` - Update record
- `deleteStudentSignup()` - Delete record
- `listStudentSignups()` - List with pagination
- `searchStudentSignups()` - Search

**Component**: `frontend/src/components/StudentSignupForm.tsx`

A fully functional signup form that:
- Validates student_id as primary key
- Collects all signup information
- Stores data in Supabase
- Shows success/error messages
- Integrates with existing auth system

## Usage Examples

### Backend - Python

```python
from app.services.student_service import StudentService

# Create student signup
result = StudentService.create_student_signup(
    student_id="2024001",
    email="john@example.com",
    full_name="John Doe",
    dream_role="software-engineer",
    additional_data={
        "phone": "+91-9876543210",
        "university": "IIT Bombay",
        "batch": 2024
    }
)

if result["success"]:
    print("Student created:", result["data"])
else:
    print("Error:", result["error"])

# Get student by ID
result = StudentService.get_student_signup("2024001")

# Search students
result = StudentService.search_students("John", search_field="full_name")

# List all with pagination
result = StudentService.list_all_students(limit=50, offset=0)

# Update student
result = StudentService.update_student_signup(
    "2024001",
    {"dream_role": "data-scientist"}
)

# Delete student
result = StudentService.delete_student_signup("2024001")
```

### Frontend - TypeScript/React

```typescript
import {
  createStudentSignup,
  getStudentSignup,
  updateStudentSignup,
  listStudentSignups,
  searchStudentSignups
} from '@/services/studentSignupService'

// Create signup
const result = await createStudentSignup({
  student_id: '2024001',
  email: 'john@example.com',
  full_name: 'John Doe',
  dream_role: 'software-engineer',
  additional_info: {
    phone: '+91-9876543210',
    university: 'IIT Bombay'
  }
})

if (result.success) {
  console.log('Student created:', result.data)
}

// Get student
const getResult = await getStudentSignup('2024001')

// Update
const updateResult = await updateStudentSignup('2024001', {
  dream_role: 'data-scientist'
})

// List students
const listResult = await listStudentSignups(50, 0)

// Search
const searchResult = await searchStudentSignups('John', 'full_name')
```

## Signup Flow

### Current Flow (Dual Storage)

```
User fills form
    ↓
Backend signup endpoint
    ├─→ SQLite: Create user record
    ├─→ SQLite: Create student profile
    ├─→ Supabase: Store student_signups record
    ├─→ Supabase: Store additional info in JSONB
    └─→ Return JWT token
    ↓
Frontend stores token
    ↓
User redirected to dashboard
```

## Data Structure

### SQLite `users` Table
```
{
  id: UUID,
  email: string,
  hashed_password: string,
  full_name: string,
  student_id: string,
  is_active: boolean,
  is_verified: boolean,
  created_at: timestamp,
  updated_at: timestamp
}
```

### Supabase `student_signups` Table
```
{
  student_id: string (PRIMARY KEY),
  email: string,
  full_name: string,
  dream_role: string,
  additional_info: {
    user_id: UUID,
    signup_date: ISO8601,
    phone?: string,
    university?: string,
    batch?: number,
    // ... any other info
  },
  status: 'active' | 'inactive' | 'suspended',
  created_at: timestamp,
  updated_at: timestamp
}
```

## Validations

### Student ID Requirements
- Required for signup
- Must be unique
- Min length: 3 characters
- Max length: 50 characters
- Format: Alphanumeric with optional hyphens/underscores

### Email Requirements
- Required for signup
- Must be valid email format
- Must be unique in both SQLite and Supabase

### Dream Role Options
- `software-engineer` (default)
- `faang-engineer`
- `backend-developer`
- `full-stack`
- `data-scientist`
- `product-manager`

## Error Handling

### Common Errors

**Student ID already registered**
```
Status: 400 Bad Request
Detail: "Student ID already registered"
```

**Email already registered**
```
Status: 400 Bad Request
Detail: "Email already registered"
```

**Supabase connection failed**
```
Logged but doesn't block signup
Warning: "Failed to store student in Supabase"
```

**Validation error**
```
Status: 422 Unprocessable Entity
Detail: Field validation error
```

## Best Practices

### For Backend Development

1. **Always use StudentService** for Supabase operations
2. **Handle errors gracefully** - Supabase failures shouldn't block signup
3. **Log important events** - Creation, updates, deletions
4. **Keep additional_info flexible** - Use JSONB for extensibility
5. **Index search fields** - Improves query performance

### For Frontend Development

1. **Validate before submission** - Use Zod schema
2. **Show clear error messages** - User-friendly copy
3. **Handle loading states** - Show spinner during submission
4. **Provide feedback** - Success/error notifications
5. **Collect optional fields gracefully** - Don't require everything

### Database Management

1. **Regular backups** - Export student data weekly
2. **Monitor growth** - Track number of signups
3. **Archive old data** - Move inactive students
4. **Review RLS policies** - Ensure data security
5. **Index optimization** - Review slow queries

## Analytics & Reporting

### Useful Queries

**Get total signups**
```sql
SELECT COUNT(*) FROM student_signups WHERE status = 'active';
```

**Dream role distribution**
```sql
SELECT dream_role, COUNT(*) as count 
FROM student_signups 
GROUP BY dream_role 
ORDER BY count DESC;
```

**Signups by date**
```sql
SELECT DATE(created_at), COUNT(*) as signups 
FROM student_signups 
GROUP BY DATE(created_at) 
ORDER BY created_at DESC;
```

**Most common universities**
```sql
SELECT 
  additional_info->>'university' as university,
  COUNT(*) as count
FROM student_signups
GROUP BY university
ORDER BY count DESC;
```

## Troubleshooting

### "Student ID already exists"
- Check if student_id is unique
- Verify table was created correctly
- Check both SQLite and Supabase

### "Supabase connection failed"
- Verify SUPABASE_URL in .env
- Verify SUPABASE_KEY in .env
- Check internet connection
- Review Supabase status

### Form won't submit
- Check browser console for errors
- Verify all required fields are filled
- Check network tab for API errors
- Verify form validation schema

### Data not in Supabase
- Check if table exists
- Verify RLS policies allow inserts
- Check Supabase table editor
- Review application logs

## Migration (if needed)

### From existing signups to Supabase

```python
from app.services.student_service import StudentService
from app.db.session import SessionLocal
from app.models.user import User

db = SessionLocal()
users = db.query(User).filter(User.student_id.isnot(None)).all()

for user in users:
    StudentService.create_student_signup(
        student_id=user.student_id,
        email=user.email,
        full_name=user.full_name,
        additional_data={"migrated": True}
    )
```

## Security Considerations

1. **Never expose SUPABASE_KEY** - Keep it secret
2. **Use RLS policies** - Control data access
3. **Validate on backend** - Don't trust frontend data
4. **Hash passwords** - Already handled in auth
5. **HTTPS only** - All connections encrypted
6. **Rate limiting** - Implement on signup endpoint

## Performance Tips

1. **Use indexes** - For frequently searched fields
2. **Paginate results** - Don't fetch all users at once
3. **Cache when possible** - Reduce database queries
4. **Use JSONB efficiently** - Structure nested data logically
5. **Monitor queries** - Review slow query logs

## References

- Supabase Docs: https://supabase.com/docs
- Backend Code: `app/services/student_service.py`
- Backend Route: `app/api/v1/auth.py`
- Frontend Service: `src/services/studentSignupService.ts`
- Component: `src/components/StudentSignupForm.tsx`
- Table Setup: `SUPABASE_TABLE_SETUP.md`

## Next Steps

1. ✅ Create the `student_signups` table in Supabase
2. ✅ Test signup with student_id as primary key
3. ✅ Verify data appears in both SQLite and Supabase
4. ✅ Add student listing page
5. ✅ Create student management dashboard
6. ✅ Set up analytics and reporting

---

**Status**: Ready for Production
**Last Updated**: 2026-12-18
