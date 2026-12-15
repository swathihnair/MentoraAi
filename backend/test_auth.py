#!/usr/bin/env python
"""Quick test to create a user and get auth token"""

import requests
import json

API_URL = "http://localhost:8000"

# Test credentials
email = "test@mentora.com"
password = "testpass123"
username = "testuser"

print("=" * 70)
print("TESTING AUTHENTICATION FLOW")
print("=" * 70)

# Step 1: Try to sign up
print("\n1. Signing up new user...")
signup_response = requests.post(
    f"{API_URL}/api/v1/auth/signup",
    json={
        "email": email,
        "password": password,
        "full_name": "Test User",
        "role": "student"
    }
)

if signup_response.status_code == 200:
    print(f"   Status: {signup_response.status_code} OK")
    signup_data = signup_response.json()
    token = signup_data.get("access_token")
    print(f"   Token: {token[:30]}...")
    print(f"   Token Type: {signup_data.get('token_type')}")
elif signup_response.status_code == 400:
    print(f"   Status: {signup_response.status_code} - User may already exist")
    # Try to login instead
    print("\n2. Logging in existing user...")
    login_response = requests.post(
        f"{API_URL}/api/v1/auth/login",
        json={"email": email, "password": password}
    )
    
    if login_response.status_code == 200:
        print(f"   Status: {login_response.status_code} OK")
        login_data = login_response.json()
        token = login_data.get("access_token")
        print(f"   Token: {token[:30]}...")
    else:
        print(f"   Status: {login_response.status_code}")
        print(f"   Response: {login_response.text}")
        exit(1)
else:
    print(f"   Status: {signup_response.status_code}")
    print(f"   Response: {signup_response.text}")
    exit(1)

# Step 2: Test LeetCode endpoint with token
print("\n3. Testing LeetCode connect endpoint...")
leetcode_response = requests.post(
    f"{API_URL}/api/v1/leetcode/connect",
    params={"username": "tourist"},
    headers={"Authorization": f"Bearer {token}"}
)

print(f"   Status: {leetcode_response.status_code}")
if leetcode_response.status_code == 200:
    print("   SUCCESS!")
    data = leetcode_response.json()
    print(f"   Profile: {json.dumps(data.get('profile_data'), indent=2)}")
elif leetcode_response.status_code in [401, 403]:
    print(f"   Error: {leetcode_response.text}")
else:
    print(f"   Response: {leetcode_response.text[:200]}")

print("\n" + "=" * 70)
print(f"AUTH TOKEN (use in frontend): {token}")
print("=" * 70)
