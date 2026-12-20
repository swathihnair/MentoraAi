# PowerShell script to test Supabase insertion

$url = "http://localhost:8000/api/v1/students/student-signup"

$body = @{
    student_id = "TEST_$(Get-Random)"
    email = "test_$(Get-Random)@example.com"
    full_name = "Test User"
    dream_role = "software-engineer"
    additional_info = @{
        university = "Test University"
        batch = 2024
    }
} | ConvertTo-Json

Write-Host "Testing Supabase insertion..."
Write-Host "URL: $url"
Write-Host "Body: $body"
Write-Host ""

$response = Invoke-WebRequest -Uri $url -Method POST -Body $body -ContentType "application/json" -Verbose

Write-Host "Status: $($response.StatusCode)"
Write-Host "Response:"
Write-Host $response.Content | ConvertFrom-Json | ConvertTo-Json

Write-Host ""
Write-Host "Check your Supabase Table Editor for the new record!"
