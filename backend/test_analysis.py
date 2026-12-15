"""
Test the analysis endpoint
"""
import requests

BASE_URL = "http://localhost:8000/api/v1/leetcode"

print("Testing career-recommendation-test endpoint...")
response = requests.get(f"{BASE_URL}/career-recommendation-test", params={"username": "swathi9633"})

if response.status_code == 200:
    data = response.json()
    print("✅ Response received")
    print(f"\nStatus: {data.get('status')}")
    print(f"Username: {data.get('username')}")
    
    recommendation = data.get('data', {})
    print(f"\n📊 Recommendation fields:")
    for key in recommendation.keys():
        print(f"  - {key}: {type(recommendation[key]).__name__}")
    
    # Check for undefined values
    print(f"\n🔍 Checking for None/undefined values:")
    for key, value in recommendation.items():
        if value is None or (isinstance(value, str) and value.lower() == "undefined"):
            print(f"  ⚠️ {key}: {value}")
        elif isinstance(value, dict):
            print(f"  - {key}: {len(value)} fields")
        elif isinstance(value, list):
            print(f"  - {key}: {len(value)} items")
        else:
            print(f"  ✅ {key}: OK")
else:
    print(f"❌ Error: {response.status_code}")
    print(response.text)
