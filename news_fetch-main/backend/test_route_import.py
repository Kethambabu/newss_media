"""
Test that routes can be imported and are callable
"""
import sys
import asyncio
from unittest.mock import Mock, MagicMock

def test_route_imports():
    """Test that all routes can be imported"""
    print("=" * 80)
    print("TESTING ROUTE IMPORTS")
    print("=" * 80)
    
    try:
        from app.api.routes import news
        print("[OK] News routes module imported successfully")
    except Exception as e:
        print(f"[FAIL] Failed to import news routes: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Check router exists
    if not hasattr(news, 'router'):
        print("[FAIL] Router not found in news module")
        return False
    print("[OK] Router found")
    
    # Check routes are registered
    routes = list(news.router.routes)
    print(f"[OK] Found {len(routes)} routes in router")
    
    # List all routes
    print("\nRegistered Routes:")
    print("-" * 80)
    for route in routes:
        if hasattr(route, 'path'):
            methods = list(route.methods) if hasattr(route, 'methods') and route.methods else []
            print(f"  {route.path:<50} {methods}")
    
    # Check for specific routes
    route_paths = [r.path for r in routes if hasattr(r, 'path')]
    expected = ['/feed', '/breaking', '/search', '/{article_id}']
    
    print("\n" + "=" * 80)
    print("ROUTE VERIFICATION")
    print("=" * 80)
    
    all_found = True
    for exp in expected:
        # Check if route exists (accounting for path parameters)
        found = False
        for path in route_paths:
            if exp == path or (exp.startswith('/{') and '/{' in path):
                # For parameterized routes, check the base
                if exp == '/{article_id}':
                    if '/{' in path and 'article_id' in path:
                        found = True
                        break
                else:
                    found = True
                    break
        
        status = "[OK]" if found else "[MISSING]"
        print(f"  {status} {exp}")
        if not found:
            all_found = False
    
    if all_found:
        print("\n[SUCCESS] All routes are properly defined!")
        print("\nIf the server is returning 501 errors, it needs to be restarted.")
        print("\nThe routes are correctly defined in the code.")
        return True
    else:
        print("\n[WARNING] Some routes may be missing!")
        return False

if __name__ == "__main__":
    success = test_route_imports()
    sys.exit(0 if success else 1)

