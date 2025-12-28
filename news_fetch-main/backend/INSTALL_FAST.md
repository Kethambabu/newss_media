# Fast Installation Guide

## Problem
Pip's dependency resolver is taking too long because of complex dependency chains (especially autogen-core and attrs).

## Solution: Install in Batches

### Option 1: Use the Batch Script (Windows - Fastest)

**Cancel the current pip installation (Ctrl+C)**, then run:

```powershell
cd backend
.\install_dependencies.bat
```

This will install packages in 5 smaller batches, which is much faster.

### Option 2: Manual Installation (Step by Step)

**Cancel the current pip installation (Ctrl+C)**, then run these commands one by one:

```powershell
# Step 1: Core FastAPI packages
pip install fastapi==0.109.0 "uvicorn[standard]==0.27.0" python-multipart==0.0.6

# Step 2: Database packages
pip install sqlalchemy==2.0.25 mysql-connector-python==8.2.0 pymysql==1.1.0

# Step 3: Pydantic (this might take a minute)
pip install "pydantic>=2.9.0" "pydantic-settings>=2.6.0" python-dotenv==1.0.0

# Step 4: AutoGen and Pinecone
pip install pyautogen==0.10.0 pinecone-client==3.2.2

# Step 5: Remaining packages
pip install "openai>=1.12.0" "httpx>=0.26.0" "aiohttp>=3.10.0" python-json-logger==2.0.7 python-dateutil==2.8.2 pytz==2024.1 apscheduler==3.10.4 websockets==12.0 pytest==7.4.4 pytest-asyncio==0.23.3
```

### Option 3: Use Legacy Resolver (Faster but less strict)

```powershell
pip install --use-deprecated=legacy-resolver -r requirements.txt
```

**Note:** Legacy resolver is faster but may miss some dependency conflicts. Use if other methods don't work.

## Why This Happens

Pip's new dependency resolver (2020+) is very thorough but can be slow when:
- Packages have many version constraints
- There are complex dependency chains
- Multiple packages need compatible versions

Installing in batches reduces the search space and makes it much faster.

## Expected Time

- Batch installation: **2-5 minutes** total
- Full pip install: **10-30+ minutes** (or may hang)

## After Installation

Verify installation:
```powershell
python -c "import fastapi, uvicorn, sqlalchemy, pyautogen, pinecone; print('All packages installed!')"
```

Then test the application:
```powershell
python -m app.main
```

