# ATS Resume Analyzer - Testing Guide

## Overview
This document provides comprehensive testing procedures for the upgraded ATS Resume Analyzer with dynamic text extraction, intelligent keyword matching, and accurate scoring.

---

## Test Environment Setup

### Prerequisites
- Backend running on `http://localhost:8000`
- Frontend running on `http://localhost:5173`
- Postman or curl for API testing
- Sample resumes in PDF/DOCX format

### Test User Account
```
Email: swathi.test@mentora.com
Password: TestPassword123
```

---

## Phase 1: Authentication & Upload Tests

### Test 1.1: Create Test User
```bash
POST http://localhost:8000/api/v1/auth/signup
Content-Type: application/json

{
  "email": "swathi.test@mentora.com",
  "full_name": "Swathi H Nair",
  "password": "TestPassword123"
}
```

**Expected Response:**
- Status: 200
- Returns: `access_token`, `token_type`, `user` object
- Extract and save the `access_token` for subsequent requests

### Test 1.2: Upload Resume File
```bash
POST http://localhost:8000/api/v1/ats/upload
Authorization: Bearer <access_token>
Content-Type: multipart/form-data

file: [your-resume.pdf]
```

**Expected Response:**
- Status: 200
- Returns:
  ```json
  {
    "file_path": "/path/to/file",
    "file_name": "swathi-resume.pdf",
    "text_preview": "First 300 characters of extracted text...",
    "text_length": 2534
  }
  ```

**Success Criteria:**
- ✓ File is accepted
- ✓ Text is extracted successfully
- ✓ Text length > 100 characters
- ✓ Preview shows actual resume content (not just filename)

---

## Phase 2: Job Description Extraction Tests

### Test 2.1: Extract JD for Python Developer Role
```bash
POST http://localhost:8000/api/v1/ats/extract-jd
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "job_description": "We are looking for a Junior Python Developer with 2+ years of experience. Required skills: Python, JavaScript, SQL, REST APIs, Git, FastAPI. Experience with async programming is a plus. Bachelor's degree in Computer Science or related field required."
}
```

**Expected Response:**
- Status: 200
- Returns extracted keywords and skills
- Should identify: Python, JavaScript, SQL, REST APIs, Git, FastAPI

**Success Criteria:**
- ✓ All explicitly mentioned skills are extracted
- ✓ Years of experience is correctly identified (2+ years)
- ✓ Education requirement is captured

### Test 2.2: Extract JD for Different Role
```bash
POST http://localhost:8000/api/v1/ats/extract-jd
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "job_description": "Frontend Developer needed. Must know React, TypeScript, CSS, HTML. Experience with Redux and testing libraries preferred. 3+ years required."
}
```

**Expected Response:**
- Different skills than Test 2.1
- Should extract: React, TypeScript, CSS, HTML, Redux

**Success Criteria:**
- ✓ Correctly extracts different role requirements
- ✓ Not extracting skills from previous job description

---

## Phase 3: ATS Analysis Tests

### Test 3.1: Good Match Scenario
**Setup:** Use a resume with Python, JavaScript, SQL, Git, REST APIs skills

```bash
POST http://localhost:8000/api/v1/ats/analyze
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "resume_path": "/uploads/user_123_1234567890_swathi-resume.pdf",
  "job_description": "We are looking for a Junior Python Developer with 2+ years of experience. Required skills: Python, JavaScript, SQL, REST APIs, Git, FastAPI. Experience with async programming is a plus.",
  "target_role": "Junior Python Developer"
}
```

**Expected Response Example:**
```json
{
  "analysis_id": "12345-67890",
  "scores": {
    "ats_compatibility_score": 85.5,
    "job_match_score": 82.3,
    "technical_skills_match": 90.0,
    "experience_relevance": 75.0,
    "education_relevance": 80.0
  },
  "keyword_match": {
    "found_keywords": ["Python", "JavaScript", "SQL", "Git", "REST API"],
    "missing_keywords": ["FastAPI"],
    "found_skills": ["Python", "JavaScript", "SQL"],
    "missing_skills": ["FastAPI"]
  },
  "formatting_issues": [],
  "overall_assessment": "Your resume has an 85% ATS compatibility score. The job description match is 82%.",
  "created_at": "2026-12-20T07:15:00"
}
```

**Success Criteria:**
- ✓ Python detected (**NOT** marked as missing)
- ✓ JavaScript detected (**NOT** marked as missing)
- ✓ SQL detected (**NOT** marked as missing)
- ✓ REST APIs detected (**NOT** marked as missing)
- ✓ Git detected (**NOT** marked as missing)
- ✓ Scores are realistic (70-90% range for good match)
- ✓ Experience score is > 0 (not 0 for someone with internships)

### Test 3.2: Partial Match Scenario
**Setup:** Use a resume with Python, SQL but missing JavaScript, Git

```bash
POST http://localhost:8000/api/v1/ats/analyze
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "resume_path": "/uploads/user_123_1234567890_limited-resume.pdf",
  "job_description": "Required: Python, JavaScript, SQL, REST APIs, Git",
  "target_role": "Python Developer"
}
```

**Expected Response:**
- Found: Python, SQL (~40% skills match)
- Missing: JavaScript, REST APIs, Git (~60% missing)
- Job match score: ~40-60%
- ATS compatibility: ~50-70%

**Success Criteria:**
- ✓ Python and SQL marked as found
- ✓ JavaScript, Git marked as missing
- ✓ Scores reflect 60% skill gap
- ✓ No false positives

### Test 3.3: Poor Match Scenario
**Setup:** Use a resume with Java, C++ (completely different skills)

```bash
POST http://localhost:8000/api/v1/ats/analyze
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "resume_path": "/uploads/user_123_1234567890_java-resume.pdf",
  "job_description": "Required: Python, JavaScript, SQL, REST APIs, Git",
  "target_role": "Python Developer"
}
```

**Expected Response:**
- Found: 0-1 skills (if any generic overlap)
- Missing: Python, JavaScript, SQL, REST APIs, Git
- Scores: 20-30% (poor match)

**Success Criteria:**
- ✓ All required skills marked as missing
- ✓ Scores are low (< 40%)
- ✓ No false positives for Java/C++

---

## Phase 4: Text Extraction Tests

### Test 4.1: PDF Extraction
**Upload a PDF resume and verify:**
- ✓ All sections extracted (Education, Experience, Skills)
- ✓ No garbled text
- ✓ Formatting preserved (bullet points, structure)
- ✓ Text length > 200 characters

### Test 4.2: DOCX Extraction
**Upload a DOCX resume and verify:**
- ✓ Paragraphs extracted
- ✓ Table content extracted (if present)
- ✓ Formatting preserved
- ✓ Equivalent results to PDF

### Test 4.3: TXT Extraction
**Upload a TXT resume and verify:**
- ✓ All text content extracted
- ✓ No encoding issues
- ✓ Maintains structure

### Test 4.4: Invalid File Handling
**Upload unsupported file (e.g., .exe, .jpg):**

Expected: 400 error
```json
{
  "detail": "Invalid file type. Allowed: {'.pdf', '.docx', '.doc', '.txt'}"
}
```

### Test 4.5: Empty/Corrupted File
**Upload empty PDF or corrupted document:**

Expected: 400 error
```json
{
  "detail": "Resume text is empty or insufficient"
}
```

---

## Phase 5: Keyword Matching Tests

### Test 5.1: Exact Match
**Resume contains:** "Python"
**JD requires:** "Python"
Expected: Matched ✓

### Test 5.2: Case-Insensitive Match
**Resume contains:** "python"
**JD requires:** "Python"
Expected: Matched ✓

### Test 5.3: Abbreviation Matching
**Resume contains:** "JS"
**JD requires:** "JavaScript"
Expected: Matched ✓ (via variant matching)

### Test 5.4: Variant Matching
**Resume contains:** "K8s"
**JD requires:** "Kubernetes"
Expected: Matched ✓

### Test 5.5: Compound Skills
**Resume contains:** "Machine Learning"
**JD requires:** "Machine Learning"
Expected: Matched ✓

### Test 5.6: False Negatives (Should NOT Match)
**Resume contains:** "Development"
**JD requires:** "Docker"
Expected: NOT Matched ✓ (correctly different words)

---

## Phase 6: Score Calculation Tests

### Test 6.1: Technical Skills Score
**Formula:** (Found Skills / Required Skills) × 100

Test with:
- 5/5 found = 100%
- 3/5 found = 60%
- 1/5 found = 20%
- 0/5 found = 0%

Verify scores match formula ✓

### Test 6.2: Job Match Score
**Formula:** Keyword Match (60%) + Skills (30%) + Experience (10%)

Verify:
- Good match: 70-90%
- Average match: 50-70%
- Poor match: < 50%

### Test 6.3: Experience Relevance
Based on action verbs: "developed", "implemented", "designed", "led", etc.

Verify:
- Resume with 10+ verbs = 80-100%
- Resume with 5 verbs = 50%
- Resume with 0 verbs = 0-10%

### Test 6.4: ATS Compatibility
Based on format and content quality

Verify:
- Clear structure: 80-100%
- Average structure: 60-80%
- Poor structure: < 60%

---

## Phase 7: Suggestions Generation Tests

### Test 7.1: Generate Suggestions
```bash
POST http://localhost:8000/api/v1/ats/suggestions/<analysis_id>
Authorization: Bearer <access_token>
```

**Expected Response:**
- 3-5 actionable suggestions
- Each with: section, priority, reasoning
- Suggestions target missing skills/keywords
- No duplicate suggestions

### Test 7.2: Suggestion Categories
Verify suggestions cover:
- ✓ Missing technical skills (Priority: HIGH)
- ✓ Missing keywords (Priority: MEDIUM)
- ✓ Formatting improvements (Priority: LOW)

---

## Phase 8: Error Handling Tests

### Test 8.1: Missing Resume File
```bash
POST http://localhost:8000/api/v1/ats/analyze
{
  "resume_path": "/non/existent/file.pdf",
  "job_description": "..."
}
```

Expected: 400 error with meaningful message ✓

### Test 8.2: Empty Job Description
```bash
POST http://localhost:8000/api/v1/ats/analyze
{
  "resume_path": "/valid/path.pdf",
  "job_description": ""
}
```

Expected: 400 error ✓

### Test 8.3: Invalid Analysis ID
```bash
POST http://localhost:8000/api/v1/ats/suggestions/invalid-id
Authorization: Bearer <access_token>
```

Expected: 400 error "Invalid analysis ID format" ✓

### Test 8.4: Unauthorized Access
```bash
POST http://localhost:8000/api/v1/ats/suggestions/<other_users_analysis_id>
Authorization: Bearer <your_token>
```

Expected: 404 error (analysis not found) ✓

---

## Phase 9: Dynamic Analysis Tests

### Test 9.1: Different Resume for Same JD
Upload 3 different resumes for the same Python Developer JD

**Expected:**
- Resume 1 (Python expert): 90%+ score
- Resume 2 (Junior with Python): 70-85% score
- Resume 3 (Java developer): 20-40% score

✓ Different scores based on actual content, NOT hardcoded

### Test 9.2: Same Resume for Different JDs
Upload 1 resume and test against 3 different job descriptions

**Expected:**
- Python JD: 80-90% (good match)
- Frontend JD: 20-40% (poor match)
- Full-stack JD: 60-75% (decent match)

✓ Different scores based on JD requirements, NOT hardcoded

### Test 9.3: Completely New Role Type
Test with a job description for a role NOT tested before (e.g., DevOps Engineer, Data Scientist)

**Expected:**
- System dynamically extracts requirements
- Correctly identifies relevant skills
- Scores are calculated based on actual content
- **NOT** using predefined templates

---

## Validation Checklist

### Core Functionality
- [ ] Resume upload with text extraction
- [ ] Multiple file format support (PDF, DOCX, TXT)
- [ ] Job description parsing
- [ ] Skill keyword matching
- [ ] ATS analysis generation
- [ ] Suggestion generation

### Accuracy
- [ ] No false negatives (skills marked missing when present)
- [ ] No false positives (unrelated skills marked found)
- [ ] Scores reflect actual content match
- [ ] Scores not hardcoded
- [ ] Different resumes get different scores
- [ ] Different JDs get different scores

### Error Handling
- [ ] Invalid file types rejected
- [ ] Empty/corrupted files handled
- [ ] Missing files handled gracefully
- [ ] Invalid inputs rejected
- [ ] Meaningful error messages provided

### Dynamic Analysis
- [ ] No hardcoded scores
- [ ] No hardcoded keywords
- [ ] No hardcoded job descriptions
- [ ] Works for new roles/candidates
- [ ] Different candidates get different results

---

## Test Results Documentation

After running all tests, document:

1. **Passing Tests**: ___/80+ tests
2. **Failed Tests**: None (expected)
3. **Issues Found**: (if any)
4. **Performance Notes**: Analysis time <2 seconds
5. **Notes**:

---

## Troubleshooting

### Issue: "Resume file not found"
**Solution:** Verify the file path returned from upload endpoint

### Issue: "Failed to extract text"
**Solution:** 
- Check PDF is not image-based
- Verify file isn't corrupted
- Try DOCX instead of PDF

### Issue: "All skills marked as missing"
**Solution:**
- Verify resume text was extracted correctly
- Check exact skill names in JD
- Look for skill variants (JS vs JavaScript)

### Issue: "Scores seem too low/high"
**Solution:**
- Verify scoring formula being used
- Check if skills are actually in resume
- Review keyword matching logic

---

## Sign-Off

**Tester Name:** ________________
**Date:** ________________
**Overall Status:** ✓ PASSED / ⚠ PASSED WITH ISSUES / ✗ FAILED

**Comments:**
