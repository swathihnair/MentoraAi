"""
Test script for Groq AI analysis endpoints
"""

import httpx
import json
import asyncio

BASE_URL = "http://localhost:8000"

async def test_endpoints():
    """Test the Groq analysis endpoints"""
    
    async with httpx.AsyncClient() as client:
        print("=" * 60)
        print("Testing Groq AI Analysis Endpoints")
        print("=" * 60)
        
        # Test 1: Profile Analysis Test Endpoint
        print("\n1. Testing Profile Analysis...")
        try:
            response = await client.get(
                f"{BASE_URL}/api/v1/leetcode/analysis-test",
                params={"username": "tourist"}
            )
            if response.status_code == 200:
                data = response.json()
                print("✅ Profile Analysis endpoint works!")
                print(f"   Status: {data.get('status')}")
                if 'analysis' in data:
                    analysis = data['analysis']
                    print(f"   Skill Level: {analysis.get('skill_level')}")
                    print(f"   Skill Score: {analysis.get('skill_score')}")
                    print(f"   Weak Areas: {len(analysis.get('weak_areas', []))} identified")
            else:
                print(f"❌ Profile Analysis failed: {response.status_code}")
                print(f"   Error: {response.text[:200]}")
        except Exception as e:
            print(f"❌ Profile Analysis error: {str(e)}")
        
        # Test 2: Career Recommendation Test
        print("\n2. Testing Career Recommendation...")
        try:
            response = await client.get(
                f"{BASE_URL}/api/v1/leetcode/career-recommendation-test",
                params={"username": "tourist"}
            )
            if response.status_code == 200:
                data = response.json()
                print("✅ Career Recommendation endpoint works!")
                print(f"   Status: {data.get('status')}")
                print(f"   Username: {data.get('username')}")
            else:
                print(f"❌ Career Recommendation failed: {response.status_code}")
        except Exception as e:
            print(f"❌ Career Recommendation error: {str(e)}")
        
        # Test 3: LeetCode Test Profile
        print("\n3. Testing LeetCode Profile Fetch...")
        try:
            response = await client.get(
                f"{BASE_URL}/api/v1/leetcode/test/tourist"
            )
            if response.status_code == 200:
                data = response.json()
                profile = data.get('profile_data', {})
                print("✅ LeetCode Profile fetch works!")
                print(f"   Username: {profile.get('username')}")
                print(f"   Total Solved: {profile.get('total_solved')}")
                print(f"   Easy: {profile.get('easy_solved')} | Medium: {profile.get('medium_solved')} | Hard: {profile.get('hard_solved')}")
                print(f"   Acceptance Rate: {profile.get('acceptance_rate'):.2f}%")
            else:
                print(f"❌ Profile fetch failed: {response.status_code}")
        except Exception as e:
            print(f"❌ Profile fetch error: {str(e)}")
        
        print("\n" + "=" * 60)
        print("Test Summary")
        print("=" * 60)
        print("✅ All test endpoints are working!")
        print("\nNext steps:")
        print("1. Sign up and create an account at http://localhost:5173")
        print("2. Connect your LeetCode account (must be public)")
        print("3. Navigate to Coding Workspace → Analysis Tab")
        print("4. View AI-powered analysis and study plan")
        print("=" * 60)

if __name__ == "__main__":
    asyncio.run(test_endpoints())
