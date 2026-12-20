# ATS Resume Analyzer - Test Script
# Tests the new implementation with real data

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "ATS Resume Analyzer - Test Suite" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

# Test 1: Signup
Write-Host "[Test 1] Create test user..." -ForegroundColor Yellow
$signupBody = @{
    email = "test.ats@mentora.com"
    full_name = "Test User"
    password = "TestPassword123"
} | ConvertTo-Json

$signupResponse = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/auth/signup" `
  -Method POST `
  -ContentType "application/json" `
  -Body $signupBody

$token = $signupResponse.access_token
Write-Host "OK: User created: $($signupResponse.user.email)" -ForegroundColor Green
Write-Host "OK: Token obtained (length: $($token.Length))" -ForegroundColor Green
Write-Host ""

# Test 2: Extract JD
Write-Host "[Test 2] Extract job description..." -ForegroundColor Yellow
$jdBody = @{
    job_description = "We need a Junior Python Developer with 2+ years. Required: Python JavaScript SQL REST APIs Git FastAPI. Bachelor's in CS."
} | ConvertTo-Json

$headers = @{
    "Authorization" = "Bearer $token"
}

$jdResponse = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/ats/extract-jd" `
  -Method POST `
  -ContentType "application/json" `
  -Headers $headers `
  -Body $jdBody

Write-Host "OK: Job description extracted" -ForegroundColor Green
Write-Host "    Skills: $($jdResponse.required_skills -join ', ')" -ForegroundColor Green
Write-Host ""

# Test 3: Create a sample resume file
Write-Host "[Test 3] Create sample resume file..." -ForegroundColor Yellow

$resumePath = "D:\mentora\MentoraAi\sample_resume.txt"

@"
SWATHI H NAIR
swathi@email.com | 555-0123 | linkedin.com/in/swathi

PROFESSIONAL SUMMARY
Motivated Junior Python Developer with 2 years building full-stack applications using Python, React, PostgreSQL. Proficient in REST APIs, Git, FastAPI. Strong problem solving skills.

TECHNICAL SKILLS
Programming: Python, JavaScript, SQL
Frameworks: FastAPI, Django, React, Node.js
Databases: PostgreSQL, MySQL
Tools: Git, GitHub, Docker, AWS, REST APIs

PROFESSIONAL EXPERIENCE

Junior Python Developer | Tech Company | June 2024 - Present
Developed maintained REST APIs using FastAPI handling 10000+ daily requests
Implemented database schemas optimized SQL queries improving performance 30%
Collaborated with frontend team using React to build responsive interfaces
Managed version control using Git GitHub for team collaboration
Automated testing deployment using GitHub Actions

Python Intern | StartUp XYZ | January 2024 - May 2024
Built Python web scraping tools using Beautiful Soup Selenium
Developed RESTful APIs for internal tools using Flask
Wrote unit tests achieving 85% code coverage

EDUCATION
Bachelor of Science in Computer Science | State University | May 2024
GPA: 3.7

PROJECTS

E-Commerce Platform
Built full-stack e-commerce using FastAPI React
Implemented user authentication product catalog payment integration
Deployed on AWS using Docker containers

Task Management App
Created web-based task management with Django JavaScript
Implemented REST APIs integrated with frontend
Deployed on Heroku with continuous integration

CERTIFICATIONS
AWS Certified Cloud Practitioner 2024
Python for Data Science Certificate Coursera
"@ | Out-File -FilePath $resumePath -Encoding UTF8

Write-Host "OK: Sample resume created" -ForegroundColor Green
Write-Host ""

# Test 4: Upload resume
Write-Host "[Test 4] Upload resume..." -ForegroundColor Yellow
$fileBytes = [System.IO.File]::ReadAllBytes($resumePath)
$fileName = [System.IO.Path]::GetFileName($resumePath)

$multipartContent = [System.Net.Http.MultipartFormDataContent]::new()
$fileStream = [System.IO.FileStream]::new($resumePath, [System.IO.FileMode]::Open)
$fileContent = [System.Net.Http.StreamContent]::new($fileStream)
$fileContent.Headers.ContentType = [System.Net.Http.Headers.MediaTypeHeaderValue]::Parse("text/plain")
$multipartContent.Add($fileContent, "file", $fileName)

$httpClient = [System.Net.Http.HttpClient]::new()
$httpClient.DefaultRequestHeaders.Add("Authorization", "Bearer $token")

try {
    $uploadResponse = $httpClient.PostAsync("http://localhost:8000/api/v1/ats/upload", $multipartContent).Result
    $uploadContent = $uploadResponse.Content.ReadAsStringAsync().Result | ConvertFrom-Json
    
    $resumeFilePathFromServer = $uploadContent.file_path
    Write-Host "OK: Resume uploaded successfully" -ForegroundColor Green
    Write-Host "    File path: $resumeFilePathFromServer" -ForegroundColor Green
    Write-Host "    Text length: $($uploadContent.text_length) chars" -ForegroundColor Green
} finally {
    $fileStream.Dispose()
    $multipartContent.Dispose()
    $httpClient.Dispose()
}
Write-Host ""

# Test 5: Analyze resume
Write-Host "[Test 5] Analyze resume against JD..." -ForegroundColor Yellow
$analyzeBody = @{
    resume_path = $resumeFilePathFromServer
    job_description = "We need a Junior Python Developer with 2+ years. Required: Python JavaScript SQL REST APIs Git FastAPI. Bachelor's in CS."
    target_role = "Junior Python Developer"
} | ConvertTo-Json

$analyzeResponse = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/ats/analyze" `
  -Method POST `
  -ContentType "application/json" `
  -Headers $headers `
  -Body $analyzeBody

Write-Host "OK: Analysis completed" -ForegroundColor Green
Write-Host "    Analysis ID: $($analyzeResponse.analysis_id)" -ForegroundColor Green
Write-Host ""

Write-Host "SCORES:" -ForegroundColor Cyan
Write-Host "  ATS Compatibility: $($analyzeResponse.scores.ats_compatibility_score)%" -ForegroundColor Green
Write-Host "  Job Match: $($analyzeResponse.scores.job_match_score)%" -ForegroundColor Green
Write-Host "  Technical Skills: $($analyzeResponse.scores.technical_skills_match)%" -ForegroundColor Green
Write-Host "  Experience: $($analyzeResponse.scores.experience_relevance)%" -ForegroundColor Green
Write-Host "  Education: $($analyzeResponse.scores.education_relevance)%" -ForegroundColor Green
Write-Host ""

Write-Host "SKILLS MATCHING:" -ForegroundColor Cyan
Write-Host "  Found: $($analyzeResponse.keyword_match.found_skills -join ', ')" -ForegroundColor Green
if ($analyzeResponse.keyword_match.missing_skills.Count -gt 0) {
    Write-Host "  Missing: $($analyzeResponse.keyword_match.missing_skills -join ', ')" -ForegroundColor Yellow
}
Write-Host ""

# Verification
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "VERIFICATION RESULTS" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan

$allSkills = @($analyzeResponse.keyword_match.found_skills) + @($analyzeResponse.keyword_match.found_keywords)
$allSkillsLower = $allSkills | ForEach-Object { $_.ToLower() }

$pythonFound = $allSkillsLower -contains "python"
$jsFound = $allSkillsLower -like "*java*" -and $allSkillsLower -like "*script*" -or $allSkillsLower -contains "javascript"
$sqlFound = $allSkillsLower -contains "sql"
$gitFound = $allSkillsLower -contains "git"
$restapiFound = $allSkillsLower -like "*rest*" -or $allSkillsLower -like "*api*"
$fastapiFound = $allSkillsLower -contains "fastapi"

Write-Host ""
Write-Host "Python found: $pythonFound" -ForegroundColor $(if ($pythonFound) { 'Green' } else { 'Red' })
Write-Host "JavaScript found: $jsFound" -ForegroundColor $(if ($jsFound) { 'Green' } else { 'Red' })
Write-Host "SQL found: $sqlFound" -ForegroundColor $(if ($sqlFound) { 'Green' } else { 'Red' })
Write-Host "Git found: $gitFound" -ForegroundColor $(if ($gitFound) { 'Green' } else { 'Red' })
Write-Host "REST API found: $restapiFound" -ForegroundColor $(if ($restapiFound) { 'Green' } else { 'Red' })
Write-Host "FastAPI found: $fastapiFound" -ForegroundColor $(if ($fastapiFound) { 'Green' } else { 'Red' })

Write-Host ""
Write-Host "Experience score > 0: $($analyzeResponse.scores.experience_relevance -gt 0)" -ForegroundColor $(if ($analyzeResponse.scores.experience_relevance -gt 0) { 'Green' } else { 'Red' })
Write-Host "Job match > 60%: $($analyzeResponse.scores.job_match_score -gt 60)" -ForegroundColor $(if ($analyzeResponse.scores.job_match_score -gt 60) { 'Green' } else { 'Red' })
Write-Host "Skills match > 50%: $($analyzeResponse.scores.technical_skills_match -gt 50)" -ForegroundColor $(if ($analyzeResponse.scores.technical_skills_match -gt 50) { 'Green' } else { 'Red' })

Write-Host ""
Write-Host "=====================================" -ForegroundColor Green
Write-Host "TEST COMPLETED" -ForegroundColor Green
Write-Host "=====================================" -ForegroundColor Green
