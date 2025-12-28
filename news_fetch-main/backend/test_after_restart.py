"""
Test script to run after server restart
"""
import requests
import json
import sys

BASE_URL = "http://localhost:8000"

def test_endpoint(name, url, params=None, expected_status=200):
    """Test an endpoint"""
    print(f"\n{'='*80}")
    print(f"Testing: {name}")
    print(f"URL: {url}")
    if params:
        print(f"Params: {params}")
    print(f"{'='*80}")
    
    try:
        response = requests.get(url, params=params, timeout=10)
        status_ok = response.status_code == expected_status
        status_icon = "✅" if status_ok else "❌"
        
        print(f"{status_icon} Status: {response.status_code} (expected: {expected_status})")
        
        if response.status_code == 200:
            try:
                data = response.json()
                if isinstance(data, list):
                    print(f"✅ Response: Array with {len(data)} items")
                    if len(data) > 0:
                        print(f"   First item keys: {list(data[0].keys())}")
                        print(f"   Sample item:")
                        print(json.dumps(data[0], indent=2))
                    else:
                        print("   (Empty array - database may be empty)")
                else:
                    print(f"✅ Response: {json.dumps(data, indent=2)}")
            except:
                print(f"   Response: {response.text[:200]}")
        else:
            print(f"❌ Error: {response.text}")
        
        return status_ok
    except requests.exceptions.ConnectionError:
        print("❌ Server not running! Please start the server first.")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    print("="*80)
    print("COMPREHENSIVE API TEST - AFTER SERVER RESTART")
    print("="*80)
    
    # Test 1: Health check
    test_endpoint("Health Check", f"{BASE_URL}/health")
    
    # Test 2: Feed endpoint - basic
    test_endpoint(
        "GET /api/v1/news/feed - Basic",
        f"{BASE_URL}/api/v1/news/feed"
    )
    
    # Test 3: Feed with parameters
    test_endpoint(
        "GET /api/v1/news/feed - With Parameters",
        f"{BASE_URL}/api/v1/news/feed",
        {"limit": 20, "offset": 0, "sort": "published_at"}
    )
    
    # Test 4: Feed with category
    test_endpoint(
        "GET /api/v1/news/feed - With Category",
        f"{BASE_URL}/api/v1/news/feed",
        {"category": "Technology", "limit": 10}
    )
    
    # Test 5: Breaking news
    test_endpoint(
        "GET /api/v1/news/breaking",
        f"{BASE_URL}/api/v1/news/breaking"
    )
    
    # Test 6: Search
    test_endpoint(
        "GET /api/v1/news/search",
        f"{BASE_URL}/api/v1/news/search",
        {"q": "technology", "limit": 10}
    )
    
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    print("\nIf all tests show ✅, the server is working correctly!")
    print("If you see 501 errors, the server needs to be restarted.")

if __name__ == "__main__":
    main()

