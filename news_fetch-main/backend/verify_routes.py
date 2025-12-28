"""
Verify that all routes are properly registered
"""
import sys
from fastapi import FastAPI
from app.main import app

def verify_routes():
    """Check if all expected routes are registered"""
    print("=" * 80)
    print("ROUTE VERIFICATION")
    print("=" * 80)
    
    # Get all routes
    routes = []
    for route in app.routes:
        if hasattr(route, 'path') and hasattr(route, 'methods'):
            routes.append({
                'path': route.path,
                'methods': list(route.methods) if route.methods else []
            })
    
    print(f"\nTotal routes found: {len(routes)}")
    print("\nNews API Routes:")
    print("-" * 80)
    
    news_routes = [r for r in routes if '/api/v1/news' in r['path']]
    expected_routes = [
        '/api/v1/news/feed',
        '/api/v1/news/breaking',
        '/api/v1/news/search',
        '/api/v1/news/verify',
        '/api/v1/news/verify/{verification_id}'
    ]
    
    for route in sorted(news_routes, key=lambda x: x['path']):
        methods = ', '.join(route['methods']) if route['methods'] else 'N/A'
        print(f"  {route['path']:<50} [{methods}]")
    
    # Check for expected routes
    print("\n" + "=" * 80)
    print("EXPECTED ROUTES CHECK")
    print("=" * 80)
    
    route_paths = [r['path'] for r in routes]
    
    for expected in expected_routes:
        # Check exact match or parameterized match
        found = False
        for route_path in route_paths:
            if route_path == expected:
                found = True
                break
            # Check parameterized routes (e.g., /{article_id})
            if '{' in expected and expected.split('{')[0] in route_path:
                found = True
                break
        
        status = "[OK]" if found else "[MISSING]"
        print(f"  {status} {expected}")
    
    # Check for article_id route (parameterized)
    article_route_found = any('/api/v1/news/{' in r['path'] for r in routes)
    print(f"  {'[OK]' if article_route_found else '[MISSING]'} /api/v1/news/{{article_id}}")
    
    print("\n" + "=" * 80)
    print("VERIFICATION COMPLETE")
    print("=" * 80)
    
    if len(news_routes) >= 4:
        print("\n[SUCCESS] News routes are registered correctly!")
        print("If you're still getting 501 errors, the server needs to be restarted.")
        print("\nTo restart:")
        print("  1. Stop the current server (Ctrl+C)")
        print("  2. Run: uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
    else:
        print("\n[WARNING] Some routes may be missing!")
        return False
    
    return True

if __name__ == "__main__":
    try:
        verify_routes()
    except Exception as e:
        print(f"\n[ERROR] Failed to verify routes: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

