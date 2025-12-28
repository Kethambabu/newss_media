# Fix Server 501 Errors - Complete Solution

## Problem
All API endpoints are returning `501 "Not implemented yet"` even though routes are correctly defined.

## Root Cause
The server is running **old cached code** that hasn't been reloaded. The routes are correctly defined in the source files, but the running server process hasn't picked up the changes.

## Solution Steps

### Step 1: Stop the Current Server
1. Find the terminal/command prompt where the server is running
2. Press `Ctrl+C` to stop the server
3. Wait for it to fully stop (you should see the prompt return)

### Step 2: Clear Python Cache (Optional but Recommended)
```powershell
# In PowerShell, from project root:
Get-ChildItem -Path backend -Recurse -Filter "__pycache__" | Remove-Item -Recurse -Force
Get-ChildItem -Path backend -Recurse -Filter "*.pyc" | Remove-Item -Force
```

### Step 3: Restart the Server
```powershell
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**IMPORTANT:** Make sure you see these messages in the startup logs:
- `Starting News & Media Intelligence Platform API`
- `Routes registered` (or similar)

### Step 4: Verify Routes are Working
Open a new terminal and run:
```powershell
python backend\test_api_endpoints.py
```

Or test manually:
```powershell
curl http://localhost:8000/api/v1/news/feed
```

## Expected Results After Fix

✅ **GET /api/v1/news/feed** → Returns `200 OK` with array of articles (or `[]` if database is empty)

✅ **GET /api/v1/news/feed?category=Technology** → Returns filtered articles

✅ **GET /api/v1/news/search?q=technology** → Returns search results

✅ **GET /api/v1/news/breaking** → Returns breaking news

✅ **GET /api/v1/news/{article_id}** → Returns single article or `404` if not found

## If Issues Persist

### Check 1: Verify Routes are Registered
```powershell
python backend\verify_routes.py
```

This should show all 4 news routes are registered.

### Check 2: Verify No Import Errors
```powershell
python -c "from app.api.routes import news; print('OK')"
```

Should print "OK" without errors.

### Check 3: Check Server Logs
Look at the server terminal output for:
- Import errors
- Database connection errors
- Route registration messages

### Check 4: Verify File Contents
Make sure `backend/app/api/routes/news.py` contains the route definitions:
- `@router.get("/feed", ...)`
- `@router.get("/breaking", ...)`
- `@router.get("/search", ...)`
- `@router.get("/{article_id}", ...)`

## Quick Fix Script

Save this as `restart_server.ps1`:

```powershell
# Stop any running uvicorn processes
Get-Process | Where-Object {$_.ProcessName -like "*uvicorn*"} | Stop-Process -Force

# Clear cache
Get-ChildItem -Path backend -Recurse -Filter "__pycache__" | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
Get-ChildItem -Path backend -Recurse -Filter "*.pyc" | Remove-Item -Force -ErrorAction SilentlyContinue

# Start server
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Then run: `.\restart_server.ps1`

## Verification

After restarting, test with:
```powershell
curl http://localhost:8000/api/v1/news/feed
```

Should return `200 OK` with JSON array (even if empty `[]`), NOT `501`.

---

## Technical Details

The routes ARE correctly defined in the code:
- ✅ All 4 routes exist in `backend/app/api/routes/news.py`
- ✅ Routes are properly registered in `backend/app/main.py`
- ✅ No syntax errors in the route definitions
- ✅ Routes are imported correctly

The ONLY issue is that the **server process needs to be restarted** to load the new code.

