"""
Test and Debug API Endpoints
Tests all news API endpoints and provides detailed error information
"""

import requests
import json
import sys
from typing import Dict, Any, Optional

BASE_URL = "http://localhost:8000"
API_BASE = f"{BASE_URL}/api/v1/news"


def print_header(text: str):
    """Print formatted header"""
    print("\n" + "=" * 80)
    print(f"  {text}")
    print("=" * 80)


def print_test(name: str, url: str, params: Optional[Dict] = None):
    """Print test information"""
    print(f"\n[TEST] {name}")
    print(f"  URL: {url}")
    if params:
        print(f"  Params: {json.dumps(params, indent=2)}")


def test_endpoint(name: str, method: str, url: str, params: Optional[Dict] = None, expected_status: int = 200):
    """Test an endpoint and print results"""
    print_test(name, url, params)
    
    try:
        if method == "GET":
            response = requests.get(url, params=params, timeout=10)
        else:
            response = requests.request(method, url, json=params, timeout=10)
        
        status_icon = "[PASS]" if response.status_code == expected_status else "[FAIL]"
        print(f"  {status_icon} Status: {response.status_code} (expected: {expected_status})")
        
        if response.status_code == expected_status:
            try:
                data = response.json()
                if isinstance(data, list):
                    print(f"  Response: Array with {len(data)} items")
                    if len(data) > 0:
                        print(f"  First item keys: {list(data[0].keys())}")
                        # Show first item as example
                        print(f"  Example item:")
                        print(json.dumps(data[0], indent=4))
                elif isinstance(data, dict):
                    print(f"  Response: Object with keys: {list(data.keys())}")
                    print(f"  Response data:")
                    print(json.dumps(data, indent=4))
                else:
                    print(f"  Response: {type(data).__name__}")
                    print(f"  Data: {data}")
            except json.JSONDecodeError:
                print(f"  Response (not JSON): {response.text[:500]}")
        else:
            print(f"  Error Response:")
            try:
                error_data = response.json()
                print(json.dumps(error_data, indent=4))
            except:
                print(f"  {response.text[:500]}")
        
        return response.status_code == expected_status
        
    except requests.exceptions.ConnectionError:
        print("  [SKIP] Server not running. Start with: uvicorn app.main:app --reload")
        return False
    except requests.exceptions.Timeout:
        print("  [FAIL] Request timeout")
        return False
    except Exception as e:
        print(f"  [ERROR] {type(e).__name__}: {str(e)}")
        return False


def main():
    """Run all endpoint tests"""
    print_header("PHASE 3.2: NEWS API ENDPOINTS - COMPREHENSIVE TEST")
    
    print("\n[INFO] Make sure the server is running:")
    print("  cd backend")
    print("  uvicorn app.main:app --reload")
    print("\n[INFO] Server should be at: http://localhost:8000")
    
    # Test 1: GET /api/v1/news/feed - Basic
    print_header("1. GET /api/v1/news/feed - Basic Request")
    test_endpoint(
        "Basic feed request",
        "GET",
        f"{API_BASE}/feed"
    )
    
    # Test 2: GET /api/v1/news/feed - With Category
    print_header("2. GET /api/v1/news/feed - With Category Filter")
    test_endpoint(
        "Feed with category filter",
        "GET",
        f"{API_BASE}/feed",
        {"category": "Technology"}
    )
    
    # Test 3: GET /api/v1/news/feed - With All Filters
    print_header("3. GET /api/v1/news/feed - With All Filters")
    test_endpoint(
        "Feed with all filters",
        "GET",
        f"{API_BASE}/feed",
        {
            "category": "Technology",
            "limit": 10,
            "offset": 0,
            "sort": "published_at",
            "credibility_min": 80,
            "sentiment": "positive"
        }
    )
    
    # Test 4: GET /api/v1/news/feed - Pagination
    print_header("4. GET /api/v1/news/feed - Pagination")
    test_endpoint(
        "Feed with pagination",
        "GET",
        f"{API_BASE}/feed",
        {"limit": 5, "offset": 0}
    )
    
    # Test 5: GET /api/v1/news/feed - Sorting
    print_header("5. GET /api/v1/news/feed - Sorting")
    test_endpoint(
        "Feed sorted by credibility",
        "GET",
        f"{API_BASE}/feed",
        {"sort": "credibility_score", "limit": 5}
    )
    
    # Test 6: GET /api/v1/news/search
    print_header("6. GET /api/v1/news/search")
    test_endpoint(
        "Search for technology articles",
        "GET",
        f"{API_BASE}/search",
        {"q": "technology", "limit": 10}
    )
    
    # Test 7: GET /api/v1/news/breaking
    print_header("7. GET /api/v1/news/breaking")
    test_endpoint(
        "Get breaking news",
        "GET",
        f"{API_BASE}/breaking"
    )
    
    # Test 8: GET /api/v1/news/breaking - With Priority
    print_header("8. GET /api/v1/news/breaking - With Priority Filter")
    test_endpoint(
        "Get critical breaking news",
        "GET",
        f"{API_BASE}/breaking",
        {"priority": "critical", "limit": 5}
    )
    
    # Test 9: GET /api/v1/news/{article_id} - Need to get a real ID first
    print_header("9. GET /api/v1/news/{article_id}")
    # First get feed to find an article ID
    try:
        feed_response = requests.get(f"{API_BASE}/feed", params={"limit": 1}, timeout=5)
        if feed_response.status_code == 200:
            articles = feed_response.json()
            if articles and len(articles) > 0:
                article_id = articles[0]["id"]
                test_endpoint(
                    f"Get article by ID: {article_id}",
                    "GET",
                    f"{API_BASE}/{article_id}"
                )
            else:
                print("\n[INFO] No articles found in database. Cannot test single article endpoint.")
                print("  Expected Output (when article exists):")
                print(json.dumps({
                    "id": "123e4567-e89b-12d3-a456-426614174000",
                    "title": "Article Title",
                    "source": "Reuters",
                    "category": "Technology",
                    "summary": "Article summary...",
                    "timestamp": "2 min ago",
                    "credibility_score": 94,
                    "sentiment": "positive",
                    "is_breaking": True,
                    "is_trending": False,
                    "image_url": "https://example.com/image.jpg",
                    "article_url": "https://example.com/article"
                }, indent=2))
        else:
            print(f"\n[SKIP] Cannot get article ID - feed returned {feed_response.status_code}")
    except:
        print("\n[SKIP] Cannot test single article endpoint - server not accessible")
    
    # Test 10: Error Cases
    print_header("10. Error Cases")
    
    # Invalid sentiment
    test_endpoint(
        "Invalid sentiment value",
        "GET",
        f"{API_BASE}/feed",
        {"sentiment": "invalid"},
        expected_status=400
    )
    
    # Empty search query
    test_endpoint(
        "Empty search query",
        "GET",
        f"{API_BASE}/search",
        {"q": ""},
        expected_status=400
    )
    
    # Non-existent article
    test_endpoint(
        "Non-existent article",
        "GET",
        f"{API_BASE}/non-existent-id-12345",
        expected_status=404
    )
    
    print_header("TEST SUMMARY")
    print("\n[INFO] All tests completed!")
    print("\nIf you see [SKIP], the server is not running.")
    print("If you see [FAIL], check the error messages above.")
    print("\nExpected behaviors:")
    print("  - Empty database returns empty arrays []")
    print("  - Invalid parameters return 400 errors")
    print("  - Non-existent resources return 404 errors")
    print("  - Database errors return 500 errors with details")


if __name__ == "__main__":
    main()

