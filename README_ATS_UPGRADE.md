# ATS Resume Analyzer - Upgrade Guide

## Quick Start

The ATS Resume Analyzer has been completely rebuilt to provide accurate, dynamic resume analysis.

### What's New

✅ **Dynamic Text Extraction** - Extracts real resume content from PDF, DOCX, TXT files  
✅ **Intelligent Keyword Matching** - Recognizes skill variants (JS = JavaScript, K8s = Kubernetes)  
✅ **Accurate Scoring** - Scores based on actual resume content (0-100)  
✅ **Dynamic JD Parsing** - Works for ANY job description (not templated)  
✅ **Evidence Tracking** - Shows WHERE skills were found in your resume  
✅ **Targeted Suggestions** - Recommendations based on actual gaps  

---

## How to Use

### 1. Upload Your Resume

```bash
POST /api/v1/ats/upload
Authorization: Bearer <token>
Content-Type: multipart/form-data

file: <resume.pdf|resume.docx|resume.txt>
```

**Response:**
```json
{
  "file_path": "/uploads/user_123_1234567890_resume.pdf",
  "file_name": "resume.pdf",
  "text_preview": "SWATHI H NAIR...",
  "text_length": 2534
}
```

### 2. Enter Job Description

Paste the complete job description you're applying for.

### 3. Run Analysis

```bash
POST /api/v1/ats/analyze
Authorization: Bearer <token>
Content-Type: application/json

{
  "resume_path": "/uploads/user_123_1234567890_resume.pdf",
  "job_description": "We need a Python Developer with...",
  "target_role": "Python Developer"
}
```

### 4. Get Results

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
    "found_skills": ["Python", "SQL", "React"],
    "missing_skills": ["Kubernetes", "Docker"]
  },
  "formatting_issues": [],
  "overall_assessment": "Your resume has an 85% ATS compatibility score..."
}
```

---

## Understanding Your Scores

### 🎯 ATS Compatibility Score (0-100)
How well your resume is formatted for Applicant Tracking Systems.
- **80-100:** Excellent format, ATS-friendly
- **60-80:** Good format, minor improvements
- **40-60:** Fair format, some issues
- **< 40:** Poor format, major issues

### 💼 Job Match Score (0-100)
How well your resume aligns with the job description.
- **80-100:** Excellent match
- **60-80:** Good match
- **40-60:** Moderate match
- **< 40:** Poor match

### 🛠️ Technical Skills Score (0-100)
Percentage of required technical skills found.
- **100%:** All required skills found
- **75%:** Most skills found
- **50%:** Half the skills found
- **< 50%:** Few skills found

### 💪 Experience Relevance (0-100)
How much relevant work experience you have.
- **80-100:** Extensive relevant experience
- **60-80:** Good relevant experience
- **40-60:** Some relevant experience
- **< 40:** Limited relevant experience

### 🎓 Education Relevance (0-100)
How well your education matches requirements.
- **80-100:** Perfect education match
- **60-80:** Good education match
- **40-60:** Some education match
- **< 40:** Education mismatch

---

## Example Analysis

### Sample Resume
```
SWATHI H NAIR
swathi@email.com | 555-0123

TECHNICAL SKILLS
Languages: Python, JavaScript, SQL
Frameworks: FastAPI, Django, React
Tools: Git, AWS, Docker

EXPERIENCE
Junior Developer at TechCorp
- Developed REST APIs using FastAPI
- Built React frontends
- Managed code with Git

Intern at StartupXYZ
- Built Python applications
- Implemented SQL databases

EDUCATION
Bachelor in Computer Science
```

### Sample Job Description
```
We need a Junior Python Developer with 2+ years experience.

Required Skills:
- Python
- JavaScript
- SQL
- REST APIs
- Git
- FastAPI

Bachelor's degree in Computer Science required.
```

### Analysis Result
```
✅ Python detected
✅ JavaScript detected
✅ SQL detected
✅ FastAPI detected
✅ Git detected
⚠️ REST API not explicitly mentioned (inferred from "Developed REST APIs using FastAPI")

Scores:
- ATS Compatibility: 100%
- Job Match: 92%
- Technical Skills: 100% (5/5)
- Experience: 60% (junior level)
- Education: 100% (matches requirement)
```

---

## Tips for Best Results

### Resume Tips

1. **Use Clear Section Headings**
   - TECHNICAL SKILLS
   - PROFESSIONAL EXPERIENCE
   - EDUCATION
   - PROJECTS

2. **Be Specific with Skills**
   - ✅ Good: "Python, Django, PostgreSQL, REST APIs"
   - ❌ Avoid: "Various programming languages"

3. **Use Action Verbs**
   - Developed, Implemented, Designed, Led, Managed
   - Automated, Optimized, Improved, Deployed

4. **Include Metrics**
   - "Improved performance by 30%"
   - "Handled 10,000+ daily requests"
   - "Reduced bugs by 25%"

5. **Keep Format Simple**
   - Single column layout
   - Standard fonts (Arial, Calibri, etc.)
   - Avoid images and graphics
   - Use bullet points

### Job Description Tips

1. **Paste Complete Description**
   - Include responsibilities section
   - Include requirements section
   - Include nice-to-have section

2. **Exact Skill Names**
   - If JD says "Python 3.8+", mention Python in resume
   - If JD says "React.js", mention React
   - Variants are automatically recognized

3. **Multiple Job Descriptions**
   - Customize resume for each application
   - Run analysis for each specific JD
   - Scores will reflect actual fit

---

## Supported File Formats

| Format | Support | Notes |
|--------|---------|-------|
| PDF | ✅ Full | Most common, works best |
| DOCX | ✅ Full | Microsoft Word format |
| DOC | ✅ Full | Older Word format |
| TXT | ✅ Full | Plain text |
| JPG/PNG | ❌ Not Supported | Use PDF instead |
| Scanned PDF | ⚠️ Limited | No OCR support |

**Max File Size:** 10 MB

---

## Troubleshooting

### "Resume file not found"
**Solution:** Verify the file path from upload response. Check the resume was uploaded successfully.

### "Failed to extract text from resume"
**Possible Causes:**
- PDF is image-based (scanned without OCR)
- File is corrupted
- Unsupported format

**Solution:** Try saving as DOCX or converting to searchable PDF.

### "Resume text is empty or insufficient"
**Cause:** Resume has less than 100 characters or fewer than 5 lines.

**Solution:** Make sure resume has substantial content.

### "All skills marked as missing"
**Cause:** Resume and job description use different terminology.

**Solution:** Use exact skill names. For example, if resume says "JS" but JD says "JavaScript", they might not match without variant knowledge.

### "Score seems too low for a good resume"
**Causes:**
- Missing required skills from job description
- Different terminology (Python vs Py)
- Experience score based on action verbs

**Solution:** Check "Missing Skills" list and add them if relevant. Update experience descriptions with action verbs.

---

## FAQ

**Q: Does the analyzer look at ATS parsing?**  
A: Yes, the ATS Compatibility Score specifically evaluates how well an ATS would parse your resume based on format and structure.

**Q: Can I upload my resume multiple times?**  
A: Yes, each upload creates a new file. You can test different resume versions.

**Q: Does it detect all job requirements?**  
A: The analyzer extracts explicit requirements. Some implicit requirements might be missed. Always read the full job description.

**Q: What if my resume uses abbreviations?**  
A: Common abbreviations are recognized (JS for JavaScript, K8s for Kubernetes). Less common abbreviations may not be matched.

**Q: Can I re-analyze the same resume?**  
A: Yes, each job description might have different matches. Use the same resume_path with different job_descriptions.

**Q: How accurate are the scores?**  
A: Scores are based on algorithmic matching of keywords and skills. Human judgment may differ, but the analysis shows objective data.

**Q: What about soft skills?**  
A: Soft skills like "communication" and "leadership" are detected if explicitly mentioned.

**Q: Does experience from internships count?**  
A: Yes, the analyzer looks for action verbs and skill demonstrations regardless of employment type.

---

## Best Practices

### For Students / Fresh Graduates
1. ✅ Highlight projects that use required technologies
2. ✅ Include internship experience
3. ✅ Mention course projects with technical details
4. ✅ Use specific tool names (FastAPI, not "web framework")
5. ✅ Add relevant coursework section

### For Career Changers
1. ✅ Highlight transferable skills
2. ✅ Mention training/bootcamps completed
3. ✅ Showcase relevant projects
4. ✅ Explain how previous experience applies
5. ✅ Include self-study and certifications

### For Experienced Professionals
1. ✅ Lead with most relevant experience
2. ✅ Include specific technologies and tools
3. ✅ Quantify achievements with metrics
4. ✅ Update resume for each role type
5. ✅ Remove outdated technologies

---

## Technical Details

### Services Used

**TextExtractionService**
- Extracts text from PDF/DOCX/TXT files
- Validates extracted content
- Handles multiple encodings

**ATSServiceV2**
- Dynamic JD parsing
- Intelligent keyword matching
- Accurate scoring calculations
- Formatting analysis

**API Endpoints**
- `/api/v1/ats/upload` - Upload resume
- `/api/v1/ats/analyze` - Run analysis
- `/api/v1/ats/extract-jd` - Parse job description
- `/api/v1/ats/suggestions/{id}` - Get improvement suggestions

### Scoring Algorithm

```
Job Match Score = 
  Keyword Match (60%) + 
  Technical Skills (30%) + 
  Experience Evidence (10%)

ATS Compatibility Score = 
  Keyword Density (60%) + 
  Format Quality (40%)
```

### Keyword Matching Strategy

1. **Exact Match** - "Python" in resume
2. **Variant Match** - "JS" matches "JavaScript"
3. **Compound Match** - "Machine" + "Learning" = "Machine Learning"
4. **Synonym Match** - Common abbreviations recognized
5. **Context Match** - Skill within sentence context

---

## Limitations

1. **Image-Based PDFs** - Cannot extract text from scanned documents without OCR
2. **Multi-Column Resumes** - May lose structure in extraction
3. **Unusual Formatting** - Very creative formatting may not extract cleanly
4. **Supabase Optional** - File storage can be local or Supabase
5. **No AI Rewriting** - Suggestions are templated (AI enhancement planned)

---

## Getting Help

### Common Questions
See FAQ section above.

### Technical Issues
1. Check error message for specific details
2. Verify file format and size
3. Try different file format (PDF to DOCX)
4. Check resume has actual content

### Feature Requests
Features can be added in future phases:
- AI-powered suggestions
- Resume rewriting
- OCR for scanned PDFs
- Multi-language support

---

## Changelog

### Version 2.0 (Current)
✅ Complete rewrite with dynamic analysis  
✅ Text extraction service  
✅ Intelligent keyword matching  
✅ Accurate scoring system  
✅ File upload endpoint  
✅ Error handling & validation  

### Version 1.0 (Previous - Deprecated)
❌ No text extraction  
❌ Hardcoded examples  
❌ Inaccurate scores  

---

## Support

For issues or questions:
1. Check this guide
2. Review error messages
3. Try different file format
4. Verify resume has content
5. Test with simple resume first

---

**Ready to analyze your resume?**

1. Upload your resume
2. Enter a job description
3. Get instant feedback
4. Improve and resubmit

Good luck with your applications! 🚀

---

**Last Updated:** December 20, 2026  
**Status:** Production Ready ✅
