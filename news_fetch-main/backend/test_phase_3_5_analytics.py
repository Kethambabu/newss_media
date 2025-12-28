"""
Test script for Phase 3.5 - Analytics Endpoints
Tests all analytics endpoints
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

def test_get_stats():
    """Test GET /api/v1/analytics/stats"""
    print_section("TEST 1: GET /api/v1/analytics/stats")
    
    url = f"{BASE_URL}/api/v1/analytics/stats"
    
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
            print(f"\n[PASS] SUCCESS - Statistics Result:")
            print(f"  Total Stats Cards: {len(data)}")
            
            for i, stat in enumerate(data, 1):
                print(f"\n  Stat Card {i}:")
                print(f"    Label: {stat.get('label')}")
                print(f"    Value: {stat.get('value')}")
                print(f"    Change: {stat.get('change')}")
                print(f"    Trend: {stat.get('trend')}")
        else:
            print(f"\n[FAIL] ERROR: {response.text}")
            
    except Exception as e:
        print(f"\n[FAIL] ERROR: {e}")

def test_get_trends():
    """Test GET /api/v1/analytics/trends"""
    print_section("TEST 2: GET /api/v1/analytics/trends")
    
    url = f"{BASE_URL}/api/v1/analytics/trends"
    params = {"limit": 10}
    
    print(f"Request URL: {url}")
    print(f"Query Parameters: {params}")
    print("\nSending request...")
    
    try:
        response = requests.get(url, params=params, timeout=10)
        
        print(f"\nResponse Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"\n[PASS] SUCCESS - Trending Topics Result:")
            print(f"  Total Topics: {len(data)}")
            
            if len(data) > 0:
                for i, topic in enumerate(data[:3], 1):
                    print(f"\n  Topic {i}:")
                    print(f"    ID: {topic.get('id')}")
                    print(f"    Name: {topic.get('name')}")
                    print(f"    Mentions: {topic.get('mentions')}")
                    print(f"    Change: {topic.get('change')}")
                    print(f"    Sentiment: {topic.get('sentiment')}")
                    print(f"    Is Hot: {topic.get('is_hot')}")
            else:
                print("  (No trending topics found)")
        else:
            print(f"\n[FAIL] ERROR: {response.text}")
            
    except Exception as e:
        print(f"\n[FAIL] ERROR: {e}")

def test_get_sentiment():
    """Test GET /api/v1/analytics/sentiment"""
    print_section("TEST 3: GET /api/v1/analytics/sentiment")
    
    url = f"{BASE_URL}/api/v1/analytics/sentiment"
    
    print(f"Request URL: {url}")
    print("\nSending request...")
    
    try:
        response = requests.get(url, timeout=10)
        
        print(f"\nResponse Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"\n[PASS] SUCCESS - Sentiment Analysis Result:")
            
            overall = data.get('overall', {})
            print(f"\n  Overall Sentiment:")
            print(f"    Positive: {overall.get('positive')}%")
            print(f"    Neutral: {overall.get('neutral')}%")
            print(f"    Negative: {overall.get('negative')}%")
            print(f"    Trend: {overall.get('trend')}")
            print(f"    Change: {overall.get('change')}")
            
            topics = data.get('topics', [])
            print(f"\n  Topics Breakdown: {len(topics)} topics")
            if len(topics) > 0:
                for i, topic in enumerate(topics[:3], 1):
                    print(f"\n    Topic {i}: {topic.get('topic')}")
                    print(f"      Positive: {topic.get('positive')}")
                    print(f"      Neutral: {topic.get('neutral')}")
                    print(f"      Negative: {topic.get('negative')}")
        else:
            print(f"\n[FAIL] ERROR: {response.text}")
            
    except Exception as e:
        print(f"\n[FAIL] ERROR: {e}")

def test_get_categories():
    """Test GET /api/v1/analytics/categories"""
    print_section("TEST 4: GET /api/v1/analytics/categories")
    
    url = f"{BASE_URL}/api/v1/analytics/categories"
    
    print(f"Request URL: {url}")
    print("\nSending request...")
    
    try:
        response = requests.get(url, timeout=10)
        
        print(f"\nResponse Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"\n[PASS] SUCCESS - Category Distribution Result:")
            print(f"  Total Categories: {len(data)}")
            
            if len(data) > 0:
                for i, category in enumerate(data[:5], 1):
                    print(f"\n  Category {i}:")
                    print(f"    Name: {category.get('name')}")
                    print(f"    Value: {category.get('value')}%")
                    print(f"    Color: {category.get('color', 'N/A')}")
            else:
                print("  (No categories found)")
        else:
            print(f"\n[FAIL] ERROR: {response.text}")
            
    except Exception as e:
        print(f"\n[FAIL] ERROR: {e}")

def test_get_trend_chart():
    """Test GET /api/v1/analytics/trend-chart"""
    print_section("TEST 5: GET /api/v1/analytics/trend-chart")
    
    url = f"{BASE_URL}/api/v1/analytics/trend-chart"
    params = {"period": "hourly"}
    
    print(f"Request URL: {url}")
    print(f"Query Parameters: {params}")
    print("\nSending request...")
    
    try:
        response = requests.get(url, params=params, timeout=10)
        
        print(f"\nResponse Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"\n[PASS] SUCCESS - Trend Chart Result (Hourly):")
            print(f"  Total Data Points: {len(data)}")
            
            if len(data) > 0:
                print(f"\n  Sample Data Points (last 3):")
                for point in data[-3:]:
                    print(f"\n    Time: {point.get('time')}")
                    print(f"      Credible: {point.get('credible')}")
                    print(f"      Fake: {point.get('fake')}")
                    print(f"      Neutral: {point.get('neutral')}")
            else:
                print("  (No trend chart data found)")
        else:
            print(f"\n[FAIL] ERROR: {response.text}")
            
    except Exception as e:
        print(f"\n[FAIL] ERROR: {e}")

def test_get_trend_chart_daily():
    """Test GET /api/v1/analytics/trend-chart with daily period"""
    print_section("TEST 6: GET /api/v1/analytics/trend-chart?period=daily")
    
    url = f"{BASE_URL}/api/v1/analytics/trend-chart"
    params = {"period": "daily"}
    
    print(f"Request URL: {url}")
    print(f"Query Parameters: {params}")
    print("\nSending request...")
    
    try:
        response = requests.get(url, params=params, timeout=10)
        
        print(f"\nResponse Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"\n[PASS] SUCCESS - Trend Chart Result (Daily):")
            print(f"  Total Data Points: {len(data)}")
            
            if len(data) > 0:
                print(f"\n  Sample Data Points (last 3):")
                for point in data[-3:]:
                    print(f"\n    Time: {point.get('time')}")
                    print(f"      Credible: {point.get('credible')}")
                    print(f"      Fake: {point.get('fake')}")
                    print(f"      Neutral: {point.get('neutral')}")
        else:
            print(f"\n[FAIL] ERROR: {response.text}")
            
    except Exception as e:
        print(f"\n[FAIL] ERROR: {e}")

def main():
    """Run all tests"""
    print("="*80)
    print("PHASE 3.5 - ANALYTICS ENDPOINTS TEST SUITE")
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
            print(f"\n[FAIL] Server health check failed: {health_response.status_code}")
            print("Please make sure the server is running!")
            sys.exit(1)
    except Exception as e:
        print(f"\n[FAIL] Cannot connect to server: {e}")
        print("Please make sure the server is running on http://localhost:8000")
        sys.exit(1)
    
    # Run tests
    test_get_stats()
    test_get_trends()
    test_get_sentiment()
    test_get_categories()
    test_get_trend_chart()
    test_get_trend_chart_daily()
    
    # Summary
    print_section("TEST SUMMARY")
    print("""
Expected Results:
1. GET /api/v1/analytics/stats:
   - Status: 200 OK
   - Response: Array of 4 StatsCard objects
   - Each card has: label, value, change, trend
   - Cards: Total Articles, High Credibility, Fake News, Trending Topics

2. GET /api/v1/analytics/trends:
   - Status: 200 OK
   - Response: Array of TrendingTopic objects
   - Each topic has: id, name, mentions, change, sentiment, is_hot

3. GET /api/v1/analytics/sentiment:
   - Status: 200 OK
   - Response: SentimentAnalysisResponse with overall and topics
   - Overall: positive, neutral, negative percentages, trend, change
   - Topics: Array of sentiment breakdown by topic

4. GET /api/v1/analytics/categories:
   - Status: 200 OK
   - Response: Array of CategoryData objects
   - Each category has: name, value (percentage), color

5. GET /api/v1/analytics/trend-chart?period=hourly:
   - Status: 200 OK
   - Response: Array of TrendDataPoint objects (last 24 hours)
   - Each point has: time, credible, fake, neutral counts

6. GET /api/v1/analytics/trend-chart?period=daily:
   - Status: 200 OK
   - Response: Array of TrendDataPoint objects (last 30 days)
   - Each point has: time, credible, fake, neutral counts
    """)

if __name__ == "__main__":
    main()

