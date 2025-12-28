"""
Test script for Phase 3.7 - API Documentation
Tests Swagger/OpenAPI documentation accessibility and completeness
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

def test_openapi_schema():
    """Test OpenAPI schema endpoint"""
    print_section("TEST 1: OpenAPI Schema Endpoint")
    
    url = f"{BASE_URL}/openapi.json"
    print(f"Request URL: {url}")
    print("\nSending request...")
    
    try:
        response = requests.get(url, timeout=10)
        print(f"\nResponse Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"\n[PASS] SUCCESS - OpenAPI Schema Retrieved:")
            print(f"  Title: {data.get('info', {}).get('title')}")
            print(f"  Version: {data.get('info', {}).get('version')}")
            print(f"  Description: {data.get('info', {}).get('description', '')[:100]}...")
            print(f"  Total Paths: {len(data.get('paths', {}))}")
            print(f"  Total Tags: {len(data.get('tags', []))}")
            
            # Check for required sections
            required_sections = ['openapi', 'info', 'paths', 'components']
            missing = [s for s in required_sections if s not in data]
            if missing:
                print(f"\n[FAIL] Missing OpenAPI sections: {missing}")
            else:
                print(f"\n[PASS] All required OpenAPI sections present")
            
            # Check paths
            paths = data.get('paths', {})
            print(f"\n  Available Endpoints:")
            for path, methods in list(paths.items())[:10]:
                print(f"    {list(methods.keys())[0].upper()} {path}")
        else:
            print(f"\n[FAIL] ERROR: {response.text}")
            
    except Exception as e:
        print(f"\n[FAIL] ERROR: {e}")

def test_swagger_ui():
    """Test Swagger UI accessibility"""
    print_section("TEST 2: Swagger UI Accessibility")
    
    url = f"{BASE_URL}/docs"
    print(f"Request URL: {url}")
    print("\nSending request...")
    
    try:
        response = requests.get(url, timeout=10)
        print(f"\nResponse Status: {response.status_code}")
        
        if response.status_code == 200:
            content = response.text
            if "swagger" in content.lower() or "openapi" in content.lower():
                print(f"\n[PASS] SUCCESS - Swagger UI is accessible")
                print(f"  Content length: {len(content)} bytes")
            else:
                print(f"\n[WARN] Swagger UI returned but may not be properly configured")
        else:
            print(f"\n[FAIL] ERROR: Status {response.status_code}")
            
    except Exception as e:
        print(f"\n[FAIL] ERROR: {e}")

def test_redoc():
    """Test ReDoc accessibility"""
    print_section("TEST 3: ReDoc Accessibility")
    
    url = f"{BASE_URL}/redoc"
    print(f"Request URL: {url}")
    print("\nSending request...")
    
    try:
        response = requests.get(url, timeout=10)
        print(f"\nResponse Status: {response.status_code}")
        
        if response.status_code == 200:
            content = response.text
            if "redoc" in content.lower():
                print(f"\n[PASS] SUCCESS - ReDoc is accessible")
                print(f"  Content length: {len(content)} bytes")
            else:
                print(f"\n[WARN] ReDoc returned but may not be properly configured")
        else:
            print(f"\n[FAIL] ERROR: Status {response.status_code}")
            
    except Exception as e:
        print(f"\n[FAIL] ERROR: {e}")

def test_endpoint_documentation():
    """Test that endpoints have proper documentation"""
    print_section("TEST 4: Endpoint Documentation Completeness")
    
    url = f"{BASE_URL}/openapi.json"
    
    try:
        response = requests.get(url, timeout=10)
        if response.status_code != 200:
            print(f"[FAIL] Cannot fetch OpenAPI schema: {response.status_code}")
            return
        
        data = response.json()
        paths = data.get('paths', {})
        
        endpoints_with_docs = 0
        endpoints_without_docs = []
        
        for path, methods in paths.items():
            for method, details in methods.items():
                if details.get('summary') or details.get('description'):
                    endpoints_with_docs += 1
                else:
                    endpoints_without_docs.append(f"{method.upper()} {path}")
        
        total_endpoints = sum(len(methods) for methods in paths.values())
        
        print(f"\n[INFO] Documentation Coverage:")
        print(f"  Total Endpoints: {total_endpoints}")
        print(f"  Documented: {endpoints_with_docs}")
        print(f"  Not Documented: {len(endpoints_without_docs)}")
        
        if endpoints_without_docs:
            print(f"\n  Endpoints without documentation:")
            for endpoint in endpoints_without_docs[:5]:
                print(f"    - {endpoint}")
        
        coverage = (endpoints_with_docs / total_endpoints * 100) if total_endpoints > 0 else 0
        print(f"\n  Coverage: {coverage:.1f}%")
        
        if coverage >= 80:
            print(f"\n[PASS] Documentation coverage is good ({coverage:.1f}%)")
        else:
            print(f"\n[WARN] Documentation coverage is low ({coverage:.1f}%)")
            
    except Exception as e:
        print(f"\n[FAIL] ERROR: {e}")

def test_error_responses():
    """Test that error responses are documented"""
    print_section("TEST 5: Error Response Documentation")
    
    url = f"{BASE_URL}/openapi.json"
    
    try:
        response = requests.get(url, timeout=10)
        if response.status_code != 200:
            print(f"[FAIL] Cannot fetch OpenAPI schema: {response.status_code}")
            return
        
        data = response.json()
        paths = data.get('paths', {})
        
        endpoints_with_errors = 0
        endpoints_without_errors = []
        
        for path, methods in paths.items():
            for method, details in methods.items():
                if 'responses' in details:
                    error_codes = [code for code in details['responses'].keys() if code.startswith('4') or code.startswith('5')]
                    if error_codes:
                        endpoints_with_errors += 1
                    else:
                        endpoints_without_errors.append(f"{method.upper()} {path}")
        
        total_endpoints = sum(len(methods) for methods in paths.values())
        
        print(f"\n[INFO] Error Response Documentation:")
        print(f"  Total Endpoints: {total_endpoints}")
        print(f"  With Error Docs: {endpoints_with_errors}")
        print(f"  Without Error Docs: {len(endpoints_without_errors)}")
        
        if endpoints_without_errors:
            print(f"\n  Endpoints without error documentation:")
            for endpoint in endpoints_without_errors[:5]:
                print(f"    - {endpoint}")
        
        coverage = (endpoints_with_errors / total_endpoints * 100) if total_endpoints > 0 else 0
        print(f"\n  Coverage: {coverage:.1f}%")
        
        if coverage >= 70:
            print(f"\n[PASS] Error documentation coverage is good ({coverage:.1f}%)")
        else:
            print(f"\n[WARN] Error documentation coverage is low ({coverage:.1f}%)")
            
    except Exception as e:
        print(f"\n[FAIL] ERROR: {e}")

def test_examples():
    """Test that endpoints have examples"""
    print_section("TEST 6: Response Example Documentation")
    
    url = f"{BASE_URL}/openapi.json"
    
    try:
        response = requests.get(url, timeout=10)
        if response.status_code != 200:
            print(f"[FAIL] Cannot fetch OpenAPI schema: {response.status_code}")
            return
        
        data = response.json()
        paths = data.get('paths', {})
        
        endpoints_with_examples = 0
        endpoints_without_examples = []
        
        for path, methods in paths.items():
            for method, details in methods.items():
                has_example = False
                if 'responses' in details:
                    for code, response_info in details['responses'].items():
                        content = response_info.get('content', {})
                        for content_type, content_info in content.items():
                            if 'example' in content_info or 'examples' in content_info:
                                has_example = True
                                break
                        if has_example:
                            break
                
                if has_example:
                    endpoints_with_examples += 1
                else:
                    endpoints_without_examples.append(f"{method.upper()} {path}")
        
        total_endpoints = sum(len(methods) for methods in paths.values())
        
        print(f"\n[INFO] Example Documentation:")
        print(f"  Total Endpoints: {total_endpoints}")
        print(f"  With Examples: {endpoints_with_examples}")
        print(f"  Without Examples: {len(endpoints_without_examples)}")
        
        coverage = (endpoints_with_examples / total_endpoints * 100) if total_endpoints > 0 else 0
        print(f"\n  Coverage: {coverage:.1f}%")
        
        if coverage >= 60:
            print(f"\n[PASS] Example coverage is good ({coverage:.1f}%)")
        else:
            print(f"\n[WARN] Example coverage is low ({coverage:.1f}%)")
            
    except Exception as e:
        print(f"\n[FAIL] ERROR: {e}")

def main():
    """Run all tests"""
    print("="*80)
    print("PHASE 3.7 - API DOCUMENTATION TEST SUITE")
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
    test_openapi_schema()
    test_swagger_ui()
    test_redoc()
    test_endpoint_documentation()
    test_error_responses()
    test_examples()
    
    # Summary
    print_section("TEST SUMMARY")
    print("""
Expected Results:
1. OpenAPI Schema (/openapi.json):
   - Status: 200 OK
   - Contains: openapi, info, paths, components
   - All endpoints documented

2. Swagger UI (/docs):
   - Status: 200 OK
   - Interactive API documentation interface
   - All endpoints visible and testable

3. ReDoc (/redoc):
   - Status: 200 OK
   - Alternative documentation interface
   - Clean, readable format

4. Endpoint Documentation:
   - All endpoints have summary and description
   - Coverage should be >= 80%

5. Error Response Documentation:
   - All endpoints document error responses (400, 404, 500, etc.)
   - Coverage should be >= 70%

6. Response Examples:
   - Endpoints include example responses
   - Coverage should be >= 60%

Documentation Links:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- OpenAPI JSON: http://localhost:8000/openapi.json
    """)

if __name__ == "__main__":
    main()

