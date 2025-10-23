"""
API Testing Script
Run this script to test all API endpoints locally.

Usage:
    python test_api.py

Requirements:
    - Flask server must be running (python app.py)
    - requests library installed (pip install requests)
"""

import requests
import json
import time


API_BASE_URL = "http://localhost:5001"


def print_section(title):
    """Print a formatted section header."""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def test_health_check():
    """Test the health check endpoint."""
    print_section("1️⃣  Testing Health Check (GET /)")
    
    try:
        response = requests.get(f"{API_BASE_URL}/")
        print(f"Status Code: {response.status_code}")
        print(f"Response:\n{json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def test_competition_endpoint(keyword="sunset beach"):
    """Test the competition score endpoint."""
    print_section(f"2️⃣  Testing Competition Score (POST /api/competition)")
    print(f"Keyword: '{keyword}'")
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/competition",
            json={"keyword": keyword},
            headers={"Content-Type": "application/json"}
        )
        print(f"Status Code: {response.status_code}")
        print(f"Response:\n{json.dumps(response.json(), indent=2)}")
        
        data = response.json()
        if "competition_score" in data:
            print(f"✅ Competition Score: {data['competition_score']:,}")
            return True
        elif "error" in data:
            print(f"⚠️  Error: {data['error']}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def test_demand_endpoint(keyword="sunset beach"):
    """Test the demand score endpoint."""
    print_section(f"3️⃣  Testing Demand Score (POST /api/demand)")
    print(f"Keyword: '{keyword}'")
    print("⏳ This may take a few seconds...")
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/demand",
            json={"keyword": keyword},
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        print(f"Status Code: {response.status_code}")
        print(f"Response:\n{json.dumps(response.json(), indent=2)}")
        
        data = response.json()
        if "demand_score" in data:
            print(f"✅ Demand Score: {data['demand_score']}/100")
            return True
        elif "error" in data:
            print(f"⚠️  Error: {data['error']}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def test_suggestions_endpoint(keyword="sunset"):
    """Test the keyword suggestions endpoint."""
    print_section(f"4️⃣  Testing Keyword Suggestions (POST /api/suggestions)")
    print(f"Keyword: '{keyword}'")
    print("⏳ This may take a few seconds...")
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/suggestions",
            json={"keyword": keyword},
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        print(f"Status Code: {response.status_code}")
        print(f"Response:\n{json.dumps(response.json(), indent=2)}")
        
        data = response.json()
        if "suggestions" in data:
            print(f"✅ Found {data['count']} suggestions")
            return True
        elif "error" in data:
            print(f"⚠️  Error: {data['error']}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def test_error_handling():
    """Test error handling with invalid requests."""
    print_section("5️⃣  Testing Error Handling")
    
    # Test missing keyword
    print("\nTest 1: Missing keyword")
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/competition",
            json={},
            headers={"Content-Type": "application/json"}
        )
        print(f"Status Code: {response.status_code}")
        print(f"Response:\n{json.dumps(response.json(), indent=2)}")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Test invalid endpoint
    print("\nTest 2: Invalid endpoint")
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/invalid",
            json={"keyword": "test"}
        )
        print(f"Status Code: {response.status_code}")
        print(f"Response:\n{json.dumps(response.json(), indent=2)}")
    except Exception as e:
        print(f"❌ Error: {e}")


def main():
    """Run all tests."""
    print("\n" + "🧪" * 30)
    print("  STOCK KEYWORD ANALYSIS API - TEST SUITE")
    print("🧪" * 30)
    print(f"\nAPI Base URL: {API_BASE_URL}")
    print("\n⚠️  Make sure the Flask server is running!")
    print("   Run: python app.py")
    
    input("\nPress Enter to start testing...")
    
    results = []
    
    # Test 1: Health check
    results.append(("Health Check", test_health_check()))
    time.sleep(1)
    
    # Test 2: Competition score
    results.append(("Competition Score", test_competition_endpoint("sunset beach")))
    time.sleep(2)
    
    # Test 3: Demand score
    results.append(("Demand Score", test_demand_endpoint("photography")))
    time.sleep(2)
    
    # Test 4: Suggestions
    results.append(("Keyword Suggestions", test_suggestions_endpoint("sunset")))
    time.sleep(2)
    
    # Test 5: Error handling
    test_error_handling()
    
    # Print summary
    print_section("📊 TEST SUMMARY")
    for test_name, passed in results:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{status} - {test_name}")
    
    passed_count = sum(1 for _, passed in results if passed)
    total_count = len(results)
    
    print(f"\n🎯 Results: {passed_count}/{total_count} tests passed")
    
    if passed_count == total_count:
        print("\n🎉 All tests passed! Your API is working correctly.")
    else:
        print("\n⚠️  Some tests failed. Check the errors above.")
    
    print("\n" + "=" * 60 + "\n")


if __name__ == "__main__":
    main()

