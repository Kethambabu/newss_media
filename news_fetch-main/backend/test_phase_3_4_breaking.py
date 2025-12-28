"""
Test script for Phase 3.4 - Breaking News Endpoints
Tests GET /api/v1/news/breaking and GET /api/v1/news/breaking/latest
"""

import requests
import json
import sys
import time

BASE_URL = "http://localhost:8000"

def print_section(title):
    """Print a section header"""
    print("\n" + "="*80)
    print(f"  {title}")
    print("="*80)

def test_get_breaking_news():
    """Test GET /api/v1/news/breaking"""
    print_section("TEST 1: GET /api/v1/news/breaking")
    
    url = f"{BASE_URL}/api/v1/news/breaking"
    
    print(f"Request URL: {url}")
    print("\nSending request...")
    
    try:
        start_time = time.time()
        response = requests.get(url, timeout=10)
        elapsed = time.time() - start_time
        
        print(f"\nResponse Status: {response.status_code}")
        print(f"Response Time: {elapsed:.2f} seconds")
        
        if response.status_code == 200:
            data = response.json()
            print(f"\n✅ SUCCESS - Breaking News Result:")
            print(f"  Total Items: {len(data)}")
            
            if len(data) > 0:
                print(f"\n  First Item:")
                item = data[0]
                print(f"    ID: {item.get('id')}")
                print(f"    Title: {item.get('title', '')[:80]}...")
                print(f"    Priority: {item.get('priority')}")
                print(f"    Time: {item.get('time')}")
                print(f"    Source: {item.get('source')}")
                print(f"    Credibility: {item.get('credibility')}")
            else:
                print("  (No breaking news found - database may be empty)")
        else:
            print(f"\n❌ ERROR: {response.text}")
            
    except Exception as e:
        print(f"\n❌ ERROR: {e}")

def test_get_breaking_news_with_priority():
    """Test GET /api/v1/news/breaking with priority filter"""
    print_section("TEST 2: GET /api/v1/news/breaking?priority=critical")
    
    url = f"{BASE_URL}/api/v1/news/breaking"
    params = {"priority": "critical", "limit": 5}
    
    print(f"Request URL: {url}")
    print(f"Query Parameters: {params}")
    print("\nSending request...")
    
    try:
        response = requests.get(url, params=params, timeout=10)
        
        print(f"\nResponse Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"\n✅ SUCCESS - Critical Priority Breaking News:")
            print(f"  Total Items: {len(data)}")
            
            if len(data) > 0:
                for i, item in enumerate(data[:3], 1):
                    print(f"\n  Item {i}:")
                    print(f"    Priority: {item.get('priority')}")
                    print(f"    Title: {item.get('title', '')[:60]}...")
            else:
                print("  (No critical priority breaking news found)")
        else:
            print(f"\n❌ ERROR: {response.text}")
            
    except Exception as e:
        print(f"\n❌ ERROR: {e}")

def test_get_latest_breaking_news():
    """Test GET /api/v1/news/breaking/latest"""
    print_section("TEST 3: GET /api/v1/news/breaking/latest")
    
    url = f"{BASE_URL}/api/v1/news/breaking/latest"
    params = {"limit": 10}
    
    print(f"Request URL: {url}")
    print(f"Query Parameters: {params}")
    print("\nSending request (expecting breaking news from last 1 hour)...")
    
    try:
        start_time = time.time()
        response = requests.get(url, params=params, timeout=10)
        elapsed = time.time() - start_time
        
        print(f"\nResponse Status: {response.status_code}")
        print(f"Response Time: {elapsed:.2f} seconds")
        
        if response.status_code == 200:
            data = response.json()
            print(f"\n✅ SUCCESS - Latest Breaking News (Last 1 Hour):")
            print(f"  Total Items: {len(data)}")
            
            if len(data) > 0:
                print(f"\n  Items (showing first 3):")
                for i, item in enumerate(data[:3], 1):
                    print(f"\n    Item {i}:")
                    print(f"      ID: {item.get('id')}")
                    print(f"      Title: {item.get('title', '')[:70]}...")
                    print(f"      Priority: {item.get('priority')}")
                    print(f"      Time: {item.get('time')}")
                    print(f"      Source: {item.get('source')}")
                    print(f"      Credibility: {item.get('credibility')}")
            else:
                print("  (No breaking news found in the last hour)")
        else:
            print(f"\n❌ ERROR: {response.text}")
            
    except Exception as e:
        print(f"\n❌ ERROR: {e}")

def test_invalid_priority():
    """Test with invalid priority"""
    print_section("TEST 4: GET /api/v1/news/breaking?priority=invalid")
    
    url = f"{BASE_URL}/api/v1/news/breaking"
    params = {"priority": "invalid"}
    
    print(f"Request URL: {url}")
    print(f"Query Parameters: {params}")
    print("\nSending request (expecting validation error)...")
    
    try:
        response = requests.get(url, params=params, timeout=10)
        
        print(f"\nResponse Status: {response.status_code}")
        
        if response.status_code == 400:
            print(f"\n✅ SUCCESS - Validation error caught correctly:")
            print(f"  {response.json().get('detail', 'Invalid priority')}")
        else:
            print(f"\n⚠️  Unexpected status: {response.status_code}")
            print(f"  {response.text}")
            
    except Exception as e:
        print(f"\n❌ ERROR: {e}")

def main():
    """Run all tests"""
    print("="*80)
    print("PHASE 3.4 - BREAKING NEWS ENDPOINTS TEST SUITE")
    print("="*80)
    print("\nMake sure the server is running on http://localhost:8000")
    print("Press Ctrl+C to cancel, or wait 5 seconds to continue...")
    
    try:
        time.sleep(5)
    except KeyboardInterrupt:
        print("\n\nTest cancelled by user")
        sys.exit(0)
    
    # Test health check first
    try:
        health_response = requests.get(f"{BASE_URL}/health", timeout=5)
        if health_response.status_code != 200:
            print(f"\n❌ Server health check failed: {health_response.status_code}")
            print("Please make sure the server is running!")
            sys.exit(1)
    except Exception as e:
        print(f"\n❌ Cannot connect to server: {e}")
        print("Please make sure the server is running on http://localhost:8000")
        sys.exit(1)
    
    # Run tests
    test_get_breaking_news()
    test_get_breaking_news_with_priority()
    test_get_latest_breaking_news()
    test_invalid_priority()
    
    # Summary
    print_section("TEST SUMMARY")
    print("""
Expected Results:
1. GET /api/v1/news/breaking:
   - Status: 200 OK
   - Response: Array of BreakingNews objects
   - Each item has: id, title, priority, time, source, credibility
   - Sorted by priority (critical > high > medium) then by recency

2. GET /api/v1/news/breaking?priority=critical:
   - Status: 200 OK
   - Response: Array of BreakingNews with priority="critical"
   - Filtered by priority level

3. GET /api/v1/news/breaking/latest:
   - Status: 200 OK
   - Response: Array of BreakingNews from last 1 hour
   - Optimized for real-time updates
   - Returns empty array if no breaking news in last hour

4. GET /api/v1/news/breaking?priority=invalid:
   - Status: 400 Bad Request
   - Response: Validation error message

Note: Breaking news items are sorted by priority first (critical > high > medium),
then by recency (most recent first).
    """)

if __name__ == "__main__":
    main()

