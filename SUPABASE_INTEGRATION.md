# Supabase Integration Guide

## Overview
Mentora AI is now configured to use Supabase for:
- File storage and management
- Database (optional, can replace SQLite)
- Authentication (optional)

## Configuration

### Environment Variables
Both frontend and backend have been configured with your Supabase credentials:

**Backend (.env)**
```
SUPABASE_URL=https://tcqitommoqxmlmsiaruy.supabase.co
SUPABASE_KEY=sb_secret_IRuxOxUcEZ51_4URBgpLvQ_D8v2ZQLM
```

**Frontend (.env)**
```
VITE_SUPABASE_URL=https://tcqitommoqxmlmsiaruy.supabase.co
VITE_SUPABASE_ANON_KEY=sb_secret_IRuxOxUcEZ51_4URBgpLvQ_D8v2ZQLM
```

## Backend Usage

### Using SupabaseService

The `app/services/supabase_service.py` provides helper methods for Supabase operations:

```python
from app.services.supabase_service import SupabaseService

# Upload a file
result = SupabaseService.upload_file(
    bucket="my-bucket",
    file_path="documents/resume.pdf",
    file_data=file_content,
    content_type="application/pdf"
)

# Download a file
file_data = SupabaseService.download_file(
    bucket="my-bucket",
    file_path="documents/resume.pdf"
)

# Get public URL
url = SupabaseService.get_public_url(
    bucket="my-bucket",
    file_path="documents/resume.pdf"
)

# List files
files = SupabaseService.list_files(
    bucket="my-bucket",
    path="documents/"
)

# Delete a file
success = SupabaseService.delete_file(
    bucket="my-bucket",
    file_path="documents/resume.pdf"
)
```

## Frontend Usage

### Using supabaseClient

The `src/services/supabaseClient.ts` provides helper functions for Supabase operations:

```typescript
import {
  uploadFile,
  downloadFile,
  deleteFile,
  getPublicUrl,
  listFiles,
  supabase
} from '@/services/supabaseClient'

// Upload a file
const { success, path, error } = await uploadFile(
  'my-bucket',
  'documents/resume.pdf',
  file
)

// Download a file
const { success, data, error } = await downloadFile(
  'my-bucket',
  'documents/resume.pdf'
)

// Get public URL
const url = getPublicUrl('my-bucket', 'documents/resume.pdf')

// List files
const { success, files, error } = await listFiles(
  'my-bucket',
  'documents/'
)

// Delete a file
const { success, error } = await deleteFile(
  'my-bucket',
  'documents/resume.pdf'
)
```

## Setting Up Supabase Buckets

You need to create storage buckets in your Supabase project for file storage:

1. Go to your Supabase dashboard
2. Click "Storage" in the left sidebar
3. Create new buckets for different purposes, e.g.:
   - `resumes` - for user resumes
   - `documents` - for general documents
   - `avatars` - for user profile pictures
   - `study-materials` - for study resources

4. Configure bucket policies as needed for public/private access

## Setting Up Supabase Database (Optional)

If you want to use Supabase PostgreSQL instead of SQLite:

1. Update your `.env` file:
   ```
   DATABASE_URL=postgresql://[user]:[password]@db.[project-id].supabase.co:5432/postgres
   ```

2. The connection string is available in Supabase Dashboard → Settings → Database

## Features Included

### Backend Service Features
- ✅ Upload files with custom content types
- ✅ Download files from storage
- ✅ Delete files
- ✅ List files in buckets
- ✅ Get public URLs for shared files
- ✅ Error handling and logging

### Frontend Client Features
- ✅ Upload files with upsert option
- ✅ Download files as Blob
- ✅ Delete files
- ✅ List files
- ✅ Get public URLs
- ✅ TypeScript support
- ✅ Error handling

## Security Notes

⚠️ **Important:** 
- The `SUPABASE_KEY` shown here appears to be a service role key (starts with `sb_secret_`). Service role keys have elevated permissions and should be kept secret.
- For frontend authentication, you should use the anon public key (different from what's shown).
- Never commit `.env` files with real credentials to version control.
- Review and configure Row Level Security (RLS) policies in Supabase for data protection.

## Testing the Integration

### Backend Test
```bash
cd backend
python -m pytest test_supabase.py
```

### Frontend Test
Create a test component that imports and uses the supabaseClient to verify connectivity.

## Troubleshooting

### "Missing Supabase environment variables"
- Ensure `.env` files are created in both frontend and backend
- Restart the development servers after creating `.env` files

### Authentication Errors
- Check that the SUPABASE_KEY has proper permissions
- Verify the SUPABASE_URL is correct

### File Upload Issues
- Ensure the bucket exists in your Supabase project
- Check bucket policies allow the operations you're trying to perform
- Verify file size is within limits (MAX_UPLOAD_SIZE_MB)

## Next Steps

1. Create storage buckets in your Supabase project
2. Test file uploads/downloads with the provided services
3. Configure bucket policies for security
4. Consider setting up RLS policies for database access
5. Implement actual file upload features in your pages/components
