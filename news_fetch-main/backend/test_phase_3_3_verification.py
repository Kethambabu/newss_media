"""
Test script for Phase 3.3 - Verification Endpoints
Tests POST /api/v1/news/verify and GET /api/v1/news/verify/{verification_id}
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

def test_post_verify_url():
    """Test POST /api/v1/news/verify with URL"""
    print_section("TEST 1: POST /api/v1/news/verify (URL)")
    
    url = f"{BASE_URL}/api/v1/news/verify"
    payload = {
        "type": "url",
        "content": "https://www.reuters.com/technology/"
    }
    
    print(f"Request URL: {url}")
    print(f"Request Body: {json.dumps(payload, indent=2)}")
    print("\nSending request...")
    
    try:
        start_time = time.time()
        response = requests.post(url, json=payload, timeout=60)
        elapsed = time.time() - start_time
        
        print(f"\nResponse Status: {response.status_code}")
        print(f"Response Time: {elapsed:.2f} seconds")
        
        if response.status_code == 200:
            data = response.json()
            print(f"\n✅ SUCCESS - Verification Result:")
            print(f"  Score: {data.get('score')}/100")
            print(f"  Verdict: {data.get('verdict')}")
            print(f"  Confidence: {data.get('confidence')}%")
            print(f"  Summary: {data.get('summary', '')[:200]}...")
            print(f"  Factors: {len(data.get('factors', []))} factors")
            print(f"  Sources: {len(data.get('sources', []))} sources")
            
            if data.get('factors'):
                print(f"\n  Factors Details:")
                for i, factor in enumerate(data['factors'][:3], 1):
                    print(f"    {i}. {factor.get('name')}: {factor.get('status')} - {factor.get('detail', '')[:80]}")
            
            if data.get('sources'):
                print(f"\n  Sources Details:")
                for i, source in enumerate(data['sources'][:3], 1):
                    print(f"    {i}. {source.get('name')}: {source.get('match')}% match")
            
            # Store verification_id for next test
            return data.get('id') if 'id' in data else None
        else:
            print(f"\n❌ ERROR: {response.text}")
            return None
            
    except requests.exceptions.Timeout:
        print("\n❌ ERROR: Request timed out (>60 seconds)")
        return None
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        return None

def test_post_verify_text():
    """Test POST /api/v1/news/verify with text"""
    print_section("TEST 2: POST /api/v1/news/verify (Text)")
    
    url = f"{BASE_URL}/api/v1/news/verify"
    payload = {
        "type": "text",
        "content": "Breaking: Major technology companies announced record-breaking quarterly earnings today. The tech sector saw unprecedented growth with companies like Apple, Microsoft, and Google reporting significant revenue increases. Industry analysts attribute this growth to increased demand for cloud services and AI technologies."
    }
    
    print(f"Request URL: {url}")
    print(f"Request Body Type: text")
    print(f"Request Content Length: {len(payload['content'])} characters")
    print("\nSending request...")
    
    try:
        start_time = time.time()
        response = requests.post(url, json=payload, timeout=60)
        elapsed = time.time() - start_time
        
        print(f"\nResponse Status: {response.status_code}")
        print(f"Response Time: {elapsed:.2f} seconds")
        
        if response.status_code == 200:
            data = response.json()
            print(f"\n✅ SUCCESS - Verification Result:")
            print(f"  Score: {data.get('score')}/100")
            print(f"  Verdict: {data.get('verdict')}")
            print(f"  Confidence: {data.get('confidence')}%")
            print(f"  Summary: {data.get('summary', '')[:200]}...")
            print(f"  Factors: {len(data.get('factors', []))} factors")
            
            # Store verification_id for next test
            return data.get('id') if 'id' in data else None
        else:
            print(f"\n❌ ERROR: {response.text}")
            return None
            
    except requests.exceptions.Timeout:
        print("\n❌ ERROR: Request timed out (>60 seconds)")
        return None
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        return None

def test_get_verification(verification_id):
    """Test GET /api/v1/news/verify/{verification_id}"""
    if not verification_id:
        print_section("TEST 3: GET /api/v1/news/verify/{verification_id}")
        print("⚠️  SKIPPED: No verification_id from previous test")
        return
    
    print_section(f"TEST 3: GET /api/v1/news/verify/{verification_id}")
    
    url = f"{BASE_URL}/api/v1/news/verify/{verification_id}"
    
    print(f"Request URL: {url}")
    print("\nSending request...")
    
    try:
        response = requests.get(url, timeout=10)
        
        print(f"\nResponse Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"\n✅ SUCCESS - Retrieved Verification:")
            print(f"  Score: {data.get('score')}/100")
            print(f"  Verdict: {data.get('verdict')}")
            print(f"  Confidence: {data.get('confidence')}%")
            print(f"  Summary: {data.get('summary', '')[:200]}...")
            print(f"  Factors: {len(data.get('factors', []))} factors")
            print(f"  Sources: {len(data.get('sources', []))} sources")
        elif response.status_code == 404:
            print(f"\n⚠️  NOT FOUND: Verification ID '{verification_id}' not found in database")
            print("   (This is expected if verification was not stored or ID is invalid)")
        else:
            print(f"\n❌ ERROR: {response.text}")
            
    except Exception as e:
        print(f"\n❌ ERROR: {e}")

def test_invalid_request():
    """Test with invalid request"""
    print_section("TEST 4: POST /api/v1/news/verify (Invalid Request)")
    
    url = f"{BASE_URL}/api/v1/news/verify"
    payload = {
        "type": "url",
        "content": "not-a-valid-url"  # Invalid URL format
    }
    
    print(f"Request URL: {url}")
    print(f"Request Body: {json.dumps(payload, indent=2)}")
    print("\nSending request (expecting validation error)...")
    
    try:
        response = requests.post(url, json=payload, timeout=10)
        
        print(f"\nResponse Status: {response.status_code}")
        
        if response.status_code == 422:
            print(f"\n✅ SUCCESS - Validation error caught correctly:")
            print(f"  {response.text}")
        else:
            print(f"\n⚠️  Unexpected status: {response.status_code}")
            print(f"  {response.text}")
            
    except Exception as e:
        print(f"\n❌ ERROR: {e}")

def test_get_invalid_id():
    """Test GET with invalid verification ID"""
    print_section("TEST 5: GET /api/v1/news/verify/{invalid_id}")
    
    invalid_id = "00000000-0000-0000-0000-000000000000"
    url = f"{BASE_URL}/api/v1/news/verify/{invalid_id}"
    
    print(f"Request URL: {url}")
    print("\nSending request (expecting 404)...")
    
    try:
        response = requests.get(url, timeout=10)
        
        print(f"\nResponse Status: {response.status_code}")
        
        if response.status_code == 404:
            print(f"\n✅ SUCCESS - 404 Not Found returned correctly:")
            print(f"  {response.json().get('detail', 'Not found')}")
        else:
            print(f"\n⚠️  Unexpected status: {response.status_code}")
            print(f"  {response.text}")
            
    except Exception as e:
        print(f"\n❌ ERROR: {e}")

def main():
    """Run all tests"""
    print("="*80)
    print("PHASE 3.3 - VERIFICATION ENDPOINTS TEST SUITE")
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
    verification_id_1 = test_post_verify_url()
    verification_id_2 = test_post_verify_text()
    test_get_verification(verification_id_1 or verification_id_2)
    test_invalid_request()
    test_get_invalid_id()
    
    # Summary
    print_section("TEST SUMMARY")
    print("""
Expected Results:
1. POST /api/v1/news/verify (URL):
   - Status: 200 OK
   - Response: VerificationResult with score, verdict, factors, sources
   - Verdict: "credible", "suspicious", or "fake"
   - Factors: Array of verification factors (Source Reputation, Cross-Reference, etc.)
   - Sources: Array of cross-reference sources (if found)

2. POST /api/v1/news/verify (Text):
   - Status: 200 OK
   - Response: VerificationResult similar to URL test
   - May have fewer sources if no similar articles found

3. GET /api/v1/news/verify/{verification_id}:
   - Status: 200 OK (if ID exists) or 404 (if not found)
   - Response: Same VerificationResult structure as POST

4. POST /api/v1/news/verify (Invalid):
   - Status: 422 Validation Error
   - Response: Validation error details

5. GET /api/v1/news/verify/{invalid_id}:
   - Status: 404 Not Found
   - Response: Error message

Note: Verification results are stored in the database and can be retrieved later.
    """)

if __name__ == "__main__":
    main()

