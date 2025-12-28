"""
Test Phase 3.2: News Feed Endpoints
Tests all news API endpoints with example requests and expected outputs
"""

import requests
import json
from typing import Dict, Any, List

# Base URL for API (adjust if running on different host/port)
BASE_URL = "http://localhost:8000"
API_BASE = f"{BASE_URL}/api/v1/news"


def print_section(title: str):
    """Print a formatted section header"""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80)


def print_test(name: str, method: str, url: str, params: Dict = None):
    """Print test information"""
    print(f"\n[TEST] {name}")
    print(f"  Method: {method}")
    print(f"  URL: {url}")
    if params:
        print(f"  Params: {json.dumps(params, indent=2)}")


def print_response(response: requests.Response, expected_status: int = 200):
    """Print response information"""
    status_icon = "[PASS]" if response.status_code == expected_status else "[FAIL]"
    print(f"  {status_icon} Status: {response.status_code} (expected: {expected_status})")
    
    if response.status_code == expected_status:
        try:
            data = response.json()
            if isinstance(data, list):
                print(f"  Response: Array with {len(data)} items")
                if len(data) > 0:
                    print(f"  First item keys: {list(data[0].keys())}")
            elif isinstance(data, dict):
                print(f"  Response: Object with keys: {list(data.keys())}")
            else:
                print(f"  Response: {type(data).__name__}")
        except:
            print(f"  Response: {response.text[:200]}")
    else:
        print(f"  Error: {response.text[:200]}")


def test_get_news_feed():
    """Test GET /api/v1/news/feed endpoint"""
    print_section("Testing GET /api/v1/news/feed")
    
    # Test 1: Basic feed request
    print_test("Basic feed request", "GET", f"{API_BASE}/feed")
    try:
        response = requests.get(f"{API_BASE}/feed")
        print_response(response)
    except requests.exceptions.ConnectionError:
        print("  [SKIP] Server not running. Start with: uvicorn app.main:app --reload")
    
    # Test 2: Feed with category filter
    print_test("Feed with category filter", "GET", f"{API_BASE}/feed", {"category": "Technology"})
    try:
        response = requests.get(f"{API_BASE}/feed", params={"category": "Technology"})
        print_response(response)
    except requests.exceptions.ConnectionError:
        print("  [SKIP] Server not running")
    
    # Test 3: Feed with pagination
    print_test("Feed with pagination", "GET", f"{API_BASE}/feed", {"limit": 10, "offset": 0})
    try:
        response = requests.get(f"{API_BASE}/feed", params={"limit": 10, "offset": 0})
        print_response(response)
    except requests.exceptions.ConnectionError:
        print("  [SKIP] Server not running")
    
    # Test 4: Feed with credibility filter
    print_test("Feed with credibility filter", "GET", f"{API_BASE}/feed", {"credibility_min": 80})
    try:
        response = requests.get(f"{API_BASE}/feed", params={"credibility_min": 80})
        print_response(response)
    except requests.exceptions.ConnectionError:
        print("  [SKIP] Server not running")
    
    # Test 5: Feed with sentiment filter
    print_test("Feed with sentiment filter", "GET", f"{API_BASE}/feed", {"sentiment": "positive"})
    try:
        response = requests.get(f"{API_BASE}/feed", params={"sentiment": "positive"})
        print_response(response)
    except requests.exceptions.ConnectionError:
        print("  [SKIP] Server not running")
    
    # Test 6: Feed with sorting
    print_test("Feed with sorting", "GET", f"{API_BASE}/feed", {"sort": "credibility_score"})
    try:
        response = requests.get(f"{API_BASE}/feed", params={"sort": "credibility_score"})
        print_response(response)
    except requests.exceptions.ConnectionError:
        print("  [SKIP] Server not running")
    
    # Test 7: Combined filters
    print_test("Feed with combined filters", "GET", f"{API_BASE}/feed", {
        "category": "Technology",
        "credibility_min": 70,
        "sentiment": "positive",
        "limit": 5
    })
    try:
        response = requests.get(f"{API_BASE}/feed", params={
            "category": "Technology",
            "credibility_min": 70,
            "sentiment": "positive",
            "limit": 5
        })
        print_response(response)
    except requests.exceptions.ConnectionError:
        print("  [SKIP] Server not running")


def test_get_article():
    """Test GET /api/v1/news/{article_id} endpoint"""
    print_section("Testing GET /api/v1/news/{article_id}")
    
    # Test 1: Get existing article
    article_id = "123e4567-e89b-12d3-a456-426614174000"  # Example ID
    print_test("Get article by ID", "GET", f"{API_BASE}/{article_id}")
    try:
        response = requests.get(f"{API_BASE}/{article_id}")
        print_response(response)
    except requests.exceptions.ConnectionError:
        print("  [SKIP] Server not running")
    
    # Test 2: Get non-existent article
    print_test("Get non-existent article", "GET", f"{API_BASE}/non-existent-id")
    try:
        response = requests.get(f"{API_BASE}/non-existent-id")
        print_response(response, expected_status=404)
    except requests.exceptions.ConnectionError:
        print("  [SKIP] Server not running")


def test_search_news():
    """Test GET /api/v1/news/search endpoint"""
    print_section("Testing GET /api/v1/news/search")
    
    # Test 1: Basic search
    print_test("Basic search", "GET", f"{API_BASE}/search", {"q": "technology"})
    try:
        response = requests.get(f"{API_BASE}/search", params={"q": "technology"})
        print_response(response)
    except requests.exceptions.ConnectionError:
        print("  [SKIP] Server not running")
    
    # Test 2: Search with limit
    print_test("Search with limit", "GET", f"{API_BASE}/search", {"q": "AI", "limit": 10})
    try:
        response = requests.get(f"{API_BASE}/search", params={"q": "AI", "limit": 10})
        print_response(response)
    except requests.exceptions.ConnectionError:
        print("  [SKIP] Server not running")
    
    # Test 3: Empty search query (should fail)
    print_test("Empty search query", "GET", f"{API_BASE}/search", {"q": ""})
    try:
        response = requests.get(f"{API_BASE}/search", params={"q": ""})
        print_response(response, expected_status=400)
    except requests.exceptions.ConnectionError:
        print("  [SKIP] Server not running")


def test_get_breaking_news():
    """Test GET /api/v1/news/breaking endpoint"""
    print_section("Testing GET /api/v1/news/breaking")
    
    # Test 1: Get all breaking news
    print_test("Get all breaking news", "GET", f"{API_BASE}/breaking")
    try:
        response = requests.get(f"{API_BASE}/breaking")
        print_response(response)
    except requests.exceptions.ConnectionError:
        print("  [SKIP] Server not running")
    
    # Test 2: Get breaking news by priority
    print_test("Get breaking news by priority", "GET", f"{API_BASE}/breaking", {"priority": "critical"})
    try:
        response = requests.get(f"{API_BASE}/breaking", params={"priority": "critical"})
        print_response(response)
    except requests.exceptions.ConnectionError:
        print("  [SKIP] Server not running")
    
    # Test 3: Get breaking news with limit
    print_test("Get breaking news with limit", "GET", f"{API_BASE}/breaking", {"limit": 5})
    try:
        response = requests.get(f"{API_BASE}/breaking", params={"limit": 5})
        print_response(response)
    except requests.exceptions.ConnectionError:
        print("  [SKIP] Server not running")


def print_expected_outputs():
    """Print expected output examples"""
    print_section("Expected Output Examples")
    
    print("\n1. GET /api/v1/news/feed")
    print("   Expected Response: Array of Article objects")
    print("   Example:")
    example_article = {
        "id": "123e4567-e89b-12d3-a456-426614174000",
        "title": "Major Technology Companies Report Record Q4 Earnings",
        "source": "Reuters",
        "category": "Technology",
        "summary": "Leading tech giants have announced better-than-expected quarterly results...",
        "timestamp": "2 min ago",
        "credibility_score": 94,
        "sentiment": "positive",
        "is_breaking": True,
        "is_trending": False,
        "image_url": "https://example.com/image.jpg",
        "article_url": "https://example.com/article"
    }
    print(json.dumps([example_article], indent=2))
    
    print("\n2. GET /api/v1/news/{article_id}")
    print("   Expected Response: Single Article object")
    print("   Example:")
    print(json.dumps(example_article, indent=2))
    
    print("\n3. GET /api/v1/news/search?q=technology")
    print("   Expected Response: Array of Article objects (semantically similar)")
    print("   Example:")
    print(json.dumps([example_article], indent=2))
    
    print("\n4. GET /api/v1/news/breaking")
    print("   Expected Response: Array of BreakingNews objects")
    print("   Example:")
    example_breaking = {
        "id": 1,
        "title": "Major Cybersecurity Breach Affects Multiple Government Agencies",
        "priority": "critical",
        "time": "2 min ago",
        "source": "Reuters",
        "credibility": 94
    }
    print(json.dumps([example_breaking], indent=2))


def print_testing_instructions():
    """Print instructions for testing"""
    print_section("How to Test Phase 3.2 Endpoints")
    
    print("\n1. Start the FastAPI server:")
    print("   cd backend")
    print("   uvicorn app.main:app --reload")
    print("\n   Server will run at: http://localhost:8000")
    
    print("\n2. Test endpoints using:")
    print("   a) This test script:")
    print("      python backend/test_phase_3_2_endpoints.py")
    print("\n   b) curl commands:")
    print("      curl http://localhost:8000/api/v1/news/feed")
    print("      curl http://localhost:8000/api/v1/news/feed?category=Technology&limit=10")
    print("      curl http://localhost:8000/api/v1/news/search?q=technology")
    print("      curl http://localhost:8000/api/v1/news/breaking")
    
    print("\n   c) FastAPI interactive docs:")
    print("      Open browser: http://localhost:8000/docs")
    print("      Test endpoints directly in the Swagger UI")
    
    print("\n3. Expected Behavior:")
    print("   - GET /feed: Returns paginated articles with filters")
    print("   - GET /{id}: Returns single article by ID")
    print("   - GET /search: Performs semantic search (Pinecone) or text search (fallback)")
    print("   - GET /breaking: Returns prioritized breaking news")
    
    print("\n4. Error Handling:")
    print("   - 404: Article not found")
    print("   - 400: Invalid query parameters")
    print("   - 500: Server error (check logs)")


def main():
    """Run all tests"""
    print("\n" + "=" * 80)
    print("  PHASE 3.2: NEWS FEED ENDPOINTS - TEST SUITE")
    print("=" * 80)
    
    print_testing_instructions()
    print_expected_outputs()
    
    test_get_news_feed()
    test_get_article()
    test_search_news()
    test_get_breaking_news()
    
    print_section("Test Summary")
    print("[INFO] Tests completed!")
    print("\nNote: Tests will show [SKIP] if server is not running.")
    print("Start the server first to see actual responses.")
    print("\n" + "=" * 80)


if __name__ == "__main__":
    main()

