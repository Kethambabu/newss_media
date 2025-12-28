"""
Debug script to test route registration
"""
import sys
import importlib

print("=" * 80)
print("DEBUGGING ROUTE REGISTRATION")
print("=" * 80)

# Clear any cached modules
if 'app.api.routes.news' in sys.modules:
    del sys.modules['app.api.routes.news']
if 'app.api.routes' in sys.modules:
    del sys.modules['app.api.routes']

# Import fresh
print("\n[1] Importing news routes module...")
try:
    from app.api.routes import news
    print(f"   ✅ Imported successfully")
    print(f"   Router has {len(news.router.routes)} routes")
except Exception as e:
    print(f"   ❌ Import failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Check routes
print("\n[2] Checking routes...")
for route in news.router.routes:
    if hasattr(route, 'path'):
        methods = list(route.methods) if hasattr(route, 'methods') and route.methods else []
        print(f"   Route: {route.path} {methods}")

# Check feed route specifically
print("\n[3] Checking feed route function...")
try:
    feed_func = None
    for route in news.router.routes:
        if hasattr(route, 'path') and route.path == '/feed':
            feed_func = route.endpoint
            break
    
    if feed_func:
        print(f"   ✅ Feed route found")
        print(f"   Function: {feed_func}")
        print(f"   Function name: {feed_func.__name__}")
        
        # Check if function has 501
        import inspect
        try:
            src = inspect.getsource(feed_func)
            if '501' in src or 'Not implemented' in src:
                print(f"   ❌ Function contains 501 or 'Not implemented'")
                print(f"   Source preview: {src[:500]}")
            else:
                print(f"   ✅ Function does NOT contain 501")
        except Exception as e:
            print(f"   ⚠️  Could not inspect source: {e}")
    else:
        print(f"   ❌ Feed route NOT found!")
except Exception as e:
    print(f"   ❌ Error checking feed route: {e}")
    import traceback
    traceback.print_exc()

# Test importing main app
print("\n[4] Testing main app import...")
try:
    from app.main import app
    print(f"   ✅ Main app imported")
    
    # Check routes in app
    feed_routes = [r for r in app.routes if hasattr(r, 'path') and '/api/v1/news/feed' in r.path]
    print(f"   Feed routes in app: {len(feed_routes)}")
    for route in feed_routes:
        print(f"     {route.path}")
except Exception as e:
    print(f"   ❌ Main app import failed: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 80)
print("DEBUG COMPLETE")
print("=" * 80)

