#!/usr/bin/env python
"""Direct test of LeetCode GraphQL API"""

import requests
import json
import time

LEETCODE_GRAPHQL_API = "https://leetcode.com/graphql"
username = "swathi9633151584"

query = """
query getUserProfile($username: String!) {
    allQuestionsCount {
        difficulty
        count
    }
    matchedUser(username: $username) {
        username
        profile {
            realName
            userAvatar
            countryName
        }
        submitStatsGlobal {
            acSubmissionNum {
                difficulty
                count
                submissions
            }
        }
    }
}
"""

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Referer": f"https://leetcode.com/{username}/",
    "Content-Type": "application/json",
}

payload = {
    "query": query,
    "variables": {"username": username}
}

print(f"Testing LeetCode API for username: {username}")
print(f"URL: {LEETCODE_GRAPHQL_API}")
print(f"Headers: {headers}")
print(f"Payload: {json.dumps(payload, indent=2)}")
print("\n" + "="*70)

try:
    response = requests.post(
        LEETCODE_GRAPHQL_API,
        json=payload,
        headers=headers,
        timeout=15
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response Headers: {dict(response.headers)}")
    print(f"\nResponse Body:")
    
    data = response.json()
    print(json.dumps(data, indent=2))
    
    if "errors" in data:
        print(f"\n[ERROR] {data['errors']}")
    
    if "data" in data and data["data"]:
        matched_user = data["data"].get("matchedUser")
        if matched_user:
            print(f"\n[SUCCESS] Found user: {matched_user.get('username')}")
        else:
            print(f"\n[NO DATA] matchedUser is null")
    
except requests.exceptions.Timeout:
    print("ERROR: Request timed out")
except requests.exceptions.RequestException as e:
    print(f"ERROR: Request failed: {e}")
except json.JSONDecodeError as e:
    print(f"ERROR: Failed to parse JSON: {e}")
    print(f"Raw Response: {response.text}")
except Exception as e:
    print(f"ERROR: {e}")
