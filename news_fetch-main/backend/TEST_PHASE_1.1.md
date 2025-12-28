# Phase 1.1 Testing Guide

## Quick Test Steps

### Step 1: Create Minimal .env File

Create a `.env` file in the `backend` directory with minimal configuration:

```env
SERVER_HOST=0.0.0.0
SERVER_PORT=8000
DEBUG=True
ENVIRONMENT=development
LOG_LEVEL=INFO
```

### Step 2: Test Application Startup

Run the FastAPI application:

```powershell
python -m app.main
```

**Expected Output:**
```
INFO:     Started server process [xxxxx]
INFO:     Waiting for application startup.
INFO:news_media: Starting News & Media Intelligence Platform API
INFO:news_media: Environment: development
INFO:news_media: Debug mode: True
INFO:news_media: Server running on 0.0.0.0:8000
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

### Step 3: Test Endpoints (Open New Terminal)

Keep the server running, open a new PowerShell window, and test:

```powershell
# Test root endpoint
curl http://localhost:8000/

# Test health endpoint
curl http://localhost:8000/health

# Test API docs (open in browser)
# http://localhost:8000/docs
```

**Expected Responses:**
- Root: `{"message": "News & Media Intelligence Platform API", "version": "1.0.0", "status": "running"}`
- Health: `{"status": "healthy", "environment": "development"}`

### Step 4: Verify All Imports Work

```powershell
python -c "from app.main import app; from app.config import settings; print('✅ All imports successful!')"
```

## Success Criteria

✅ Server starts without errors  
✅ Root endpoint returns correct JSON  
✅ Health endpoint works  
✅ API documentation loads at /docs  
✅ No import errors  
✅ Logs are created in `logs/app.log`  

## If Tests Pass

You can proceed to **Phase 1.2: Database Setup**

## If Tests Fail

Check:
1. `.env` file exists and is configured
2. All dependencies are installed
3. You're in the `backend` directory
4. Virtual environment is activated

