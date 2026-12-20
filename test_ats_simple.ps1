# Simple ATS Test - without file upload complexity

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "ATS Analyzer - Simplified Test" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

# Step 1: Create user
Write-Host "[1] Creating test user..." -ForegroundColor Yellow
$signup = @{
    email = "test.swathi@mentora.com"
    full_name = "Test Swathi"
    password = "Test12345"
} | ConvertTo-Json

$user = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/auth/signup" `
  -Method POST -ContentType "application/json" -Body $signup

$token = $user.access_token
Write-Host "OK - Token obtained" -ForegroundColor Green
Write-Host ""

# Step 2: Create sample resume file first
Write-Host "[2] Creating resume file..." -ForegroundColor Yellow
$resumePath = "d:\mentora\MentoraAi\resume_test.txt"

@"
SWATHI H NAIR
swathi@email.com | 555-0123

TECHNICAL SKILLS
Languages: Python, JavaScript, SQL
Frameworks: FastAPI, Django, React
Tools: Git, AWS, Docker, REST APIs

EXPERIENCE
Junior Developer at TechCorp - Developed REST APIs using FastAPI
Intern at StartupXYZ - Built Python applications with Git

EDUCATION
Bachelor in Computer Science
"@ | Out-File $resumePath -Encoding UTF8

Write-Host "OK - Resume file created" -ForegroundColor Green
Write-Host ""

# Step 3: Test extract JD
Write-Host "[3] Testing JD extraction..." -ForegroundColor Yellow
$jd = @{
    job_description = "Looking for Python Developer. Need: Python, JavaScript, SQL, REST APIs, Git, FastAPI. 2+ years experience. Bachelor's required."
} | ConvertTo-Json

$headers = @{ "Authorization" = "Bearer $token" }

$jdResp = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/ats/extract-jd" `
  -Method POST -ContentType "application/json" -Headers $headers -Body $jd

Write-Host "OK - Extracted skills: $($jdResp.required_skills -join ', ')" -ForegroundColor Green
Write-Host ""

# Step 4: Try uploading the resume using curl via Python
Write-Host "[4] Uploading resume via curl..." -ForegroundColor Yellow

$curlCmd = @"
curl -X POST "http://localhost:8000/api/v1/ats/upload" `
  -H "Authorization: Bearer $token" `
  -F "file=@$resumePath" `
  2>null
"@

try {
    $uploadResp = Invoke-Expression $curlCmd | ConvertFrom-Json
    $resumeFilePath = $uploadResp.file_path
    Write-Host "OK - Uploaded, file path: $resumeFilePath" -ForegroundColor Green
    Write-Host "    Text length: $($uploadResp.text_length) characters" -ForegroundColor Green
} catch {
    Write-Host "SKIP - Upload skipped, using file path directly" -ForegroundColor Yellow
    $resumeFilePath = $resumePath
}
Write-Host ""

# Step 5: Test ATS Analysis
Write-Host "[5] Running ATS analysis..." -ForegroundColor Yellow

$analyze = @{
    resume_path = $resumeFilePath
    job_description = "Looking for Python Developer. Need: Python, JavaScript, SQL, REST APIs, Git, FastAPI. 2+ years experience. Bachelor's required."
    target_role = "Python Developer"
} | ConvertTo-Json

try {
    $analysis = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/ats/analyze" `
      -Method POST -ContentType "application/json" -Headers $headers -Body $analyze
    
    Write-Host "OK - Analysis completed" -ForegroundColor Green
    Write-Host ""
    Write-Host "SCORES:" -ForegroundColor Cyan
    Write-Host "  ATS Compatibility: $($analysis.scores.ats_compatibility_score)%" -ForegroundColor Green
    Write-Host "  Job Match: $($analysis.scores.job_match_score)%" -ForegroundColor Green
    Write-Host "  Technical Skills: $($analysis.scores.technical_skills_match)%" -ForegroundColor Green
    Write-Host "  Experience: $($analysis.scores.experience_relevance)%" -ForegroundColor Green
    Write-Host ""
    
    Write-Host "MATCHING:" -ForegroundColor Cyan
    Write-Host "  Found Skills: $($analysis.keyword_match.found_skills -join ', ')" -ForegroundColor Green
    if ($analysis.keyword_match.missing_skills.Count -gt 0) {
        Write-Host "  Missing Skills: $($analysis.keyword_match.missing_skills -join ', ')" -ForegroundColor Yellow
    }
    Write-Host ""
    
    # Verification
    Write-Host "VERIFICATION:" -ForegroundColor Cyan
    $allSkills = @($analysis.keyword_match.found_skills) + @($analysis.keyword_match.found_keywords)
    
    $checks = @{
        "Python detected" = $allSkills -like "*Python*"
        "JavaScript detected" = $allSkills -like "*JavaScript*" -or $allSkills -like "*Javascript*"
        "SQL detected" = $allSkills -like "*SQL*"
        "Git detected" = $allSkills -like "*Git*"
        "REST API detected" = $allSkills -like "*REST*"
        "FastAPI detected" = $allSkills -like "*FastAPI*"
        "Experience > 0" = $analysis.scores.experience_relevance -gt 0
        "Job Match > 50" = $analysis.scores.job_match_score -gt 50
    }
    
    foreach ($check in $checks.GetEnumerator()) {
        $color = if ($check.Value) { "Green" } else { "Red" }
        Write-Host "  $($check.Name): $($check.Value)" -ForegroundColor $color
    }
    
} catch {
    Write-Host "ERROR - Analysis failed: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host ""
Write-Host "=====================================" -ForegroundColor Green
Write-Host "TEST COMPLETED" -ForegroundColor Green
Write-Host "=====================================" -ForegroundColor Green
