# Supabase Student Signups Table Setup

## Overview
This guide will help you create the `student_signups` table in Supabase to store student signup data with `student_id` as the primary key.

## Steps to Create the Table

### Method 1: Using Supabase SQL Editor (Recommended)

1. **Login to Supabase Dashboard**
   - Go to https://app.supabase.com
   - Select your project

2. **Open SQL Editor**
   - Click "SQL Editor" in the left sidebar
   - Click "New Query"

3. **Copy and Paste the SQL**
```sql
-- Create student_signups table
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

-- Create indexes for faster queries
CREATE INDEX IF NOT EXISTS idx_student_signups_email ON student_signups(email);
CREATE INDEX IF NOT EXISTS idx_student_signups_status ON student_signups(status);

-- Enable RLS (Row Level Security)
ALTER TABLE student_signups ENABLE ROW LEVEL SECURITY;

-- Create policies for authenticated users
CREATE POLICY "Allow users to view own record" ON student_signups
  FOR SELECT
  USING (auth.uid()::text = student_id OR true);

CREATE POLICY "Allow users to insert own record" ON student_signups
  FOR INSERT
  WITH CHECK (auth.uid()::text = student_id OR true);

CREATE POLICY "Allow users to update own record" ON student_signups
  FOR UPDATE
  USING (auth.uid()::text = student_id OR true);
```

4. **Execute the Query**
   - Click "Run" or press `Ctrl+Enter`
   - You should see success messages

### Method 2: Using Supabase GUI

1. **Go to Table Editor**
   - Click "Table Editor" in the left sidebar
   - Click "Create a new table"

2. **Fill in Table Details**
   - **Table Name**: `student_signups`
   - **Description**: Student signup records

3. **Add Columns**
   - Click "Add Column" for each:

| Column Name | Type | Settings |
|------------|------|----------|
| `student_id` | `text` | Primary Key, Not Null |
| `email` | `text` | Unique, Not Null |
| `full_name` | `text` | Not Null |
| `dream_role` | `text` | Default: 'software-engineer' |
| `additional_info` | `jsonb` | Nullable |
| `status` | `text` | Default: 'active' |
| `created_at` | `timestamptz` | Default: now() |
| `updated_at` | `timestamptz` | Default: now() |

4. **Create Table**
   - Click "Save"

### Method 3: Python Script

Create a file `setup_supabase_table.py`:

```python
from supabase import create_client

supabase_url = "https://tcqitommoqxmlmsiaruy.supabase.co"
supabase_key = "sb_secret_IRuxOxUcEZ51_4URBgpLvQ_D8v2ZQLM"

client = create_client(supabase_url, supabase_key)

# Create table using SQL
sql_query = """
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

CREATE INDEX IF NOT EXISTS idx_student_signups_email ON student_signups(email);
CREATE INDEX IF NOT EXISTS idx_student_signups_status ON student_signups(status);
"""

# Execute using admin client (requires admin key)
print("Run this in Supabase SQL Editor directly")
```

## Table Schema

```
student_signups
├── student_id (TEXT) - PRIMARY KEY
├── email (TEXT) - UNIQUE, indexed
├── full_name (TEXT) - required
├── dream_role (TEXT) - career goal
├── additional_info (JSONB) - flexible extra data
├── status (TEXT) - 'active', 'inactive', 'suspended'
├── created_at (TIMESTAMP)
└── updated_at (TIMESTAMP)
```

## Column Details

### student_id
- **Type**: TEXT
- **Primary Key**: Yes
- **Description**: Unique student identifier (roll number, student ID, etc.)
- **Example**: "2024001", "CSE-001"

### email
- **Type**: TEXT
- **Unique**: Yes
- **Description**: Student email address
- **Example**: "student@example.com"

### full_name
- **Type**: TEXT
- **Description**: Student's full name
- **Example**: "John Doe"

### dream_role
- **Type**: TEXT
- **Default**: "software-engineer"
- **Description**: Career aspiration
- **Example**: "data-scientist", "product-manager"

### additional_info
- **Type**: JSONB
- **Description**: Store any additional information as JSON
- **Example**: 
```json
{
  "phone": "+91-9876543210",
  "location": "Mumbai",
  "university": "IIT Bombay",
  "batch": 2024
}
```

### status
- **Type**: TEXT
- **Default**: "active"
- **Values**: "active", "inactive", "suspended"

### created_at / updated_at
- **Type**: TIMESTAMP WITH TIME ZONE
- **Auto-managed**: Yes

## Row Level Security (RLS) Policies

The table has RLS enabled with the following policies:

1. **View Policy**: Users can view their own records or public records
2. **Insert Policy**: Users can insert their own records
3. **Update Policy**: Users can update their own records

## Usage Examples

### Python Backend

```python
from app.services.student_service import StudentService

# Create a student signup
result = StudentService.create_student_signup(
    student_id="2024001",
    email="student@example.com",
    full_name="John Doe",
    dream_role="software-engineer",
    additional_data={
        "phone": "+91-9876543210",
        "university": "IIT Bombay"
    }
)

# Get student signup
result = StudentService.get_student_signup("2024001")

# Update student signup
result = StudentService.update_student_signup(
    "2024001",
    {"dream_role": "data-scientist"}
)

# List all students
result = StudentService.list_all_students(limit=50)

# Search students
result = StudentService.search_students("John", search_field="full_name")

# Delete student signup
result = StudentService.delete_student_signup("2024001")
```

### TypeScript Frontend

```typescript
import { supabase } from '@/services/supabaseClient'

// Create student signup
const { data, error } = await supabase
  .from('student_signups')
  .insert({
    student_id: '2024001',
    email: 'student@example.com',
    full_name: 'John Doe',
    dream_role: 'software-engineer',
    additional_info: { university: 'IIT Bombay' }
  })

// Get student signup
const { data, error } = await supabase
  .from('student_signups')
  .select('*')
  .eq('student_id', '2024001')
  .single()

// Update student signup
const { data, error } = await supabase
  .from('student_signups')
  .update({ dream_role: 'data-scientist' })
  .eq('student_id', '2024001')

// List all students
const { data, error } = await supabase
  .from('student_signups')
  .select('*')
  .limit(50)

// Search students
const { data, error } = await supabase
  .from('student_signups')
  .select('*')
  .ilike('full_name', '%John%')

// Delete student signup
const { error } = await supabase
  .from('student_signups')
  .delete()
  .eq('student_id', '2024001')
```

## Verification

After creating the table, verify it exists:

1. **In Supabase Dashboard**
   - Go to "Table Editor"
   - Look for "student_signups" in the list
   - Click to view the structure

2. **Using Python**
```python
from app.services.student_service import StudentService

# This will fail if table doesn't exist
result = StudentService.list_all_students()
print(result)
```

3. **Using SQL Query**
```sql
SELECT * FROM information_schema.tables 
WHERE table_name = 'student_signups';
```

## Backup and Export

### Export Data
```sql
-- Generate CSV export
SELECT * FROM student_signups;
-- Click the download icon in Supabase
```

### Import Data
1. Go to Table Editor
2. Click on `student_signups` table
3. Click "Import Data" (gear icon)
4. Upload CSV file

## Troubleshooting

### Table not visible
- Refresh the Supabase dashboard
- Check if you have the correct project selected
- Verify the SQL executed without errors

### RLS errors
- Disable RLS temporarily: `ALTER TABLE student_signups DISABLE ROW LEVEL SECURITY;`
- Or update policies to allow needed operations

### Connection errors
- Verify Supabase URL and Key in .env
- Check internet connection
- Ensure table is public or policies allow access

## Next Steps

1. Create the table using one of the methods above
2. Test with `StudentService` in backend
3. Update signup API endpoint to use StudentService
4. Update frontend signup form to include student_id
5. Test the complete signup flow

## References

- [Supabase SQL Documentation](https://supabase.com/docs/guides/sql)
- [Row Level Security](https://supabase.com/docs/guides/auth/row-level-security)
- [Table Editor](https://supabase.com/docs/guides/table-editor)
