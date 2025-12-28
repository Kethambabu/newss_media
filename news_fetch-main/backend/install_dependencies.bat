@echo off
echo Installing dependencies in batches to avoid long resolution times...
echo.

echo [1/5] Installing core FastAPI packages...
pip install fastapi==0.109.0 uvicorn[standard]==0.27.0 python-multipart==0.0.6
if errorlevel 1 goto error

echo [2/5] Installing database packages...
pip install sqlalchemy==2.0.25 mysql-connector-python==8.2.0 pymysql==1.1.0
if errorlevel 1 goto error

echo [3/5] Installing Pydantic and settings...
pip install "pydantic>=2.9.0" "pydantic-settings>=2.6.0" python-dotenv==1.0.0
if errorlevel 1 goto error

echo [4/5] Installing AutoGen and Pinecone...
pip install pyautogen==0.10.0 pinecone-client==3.2.2
if errorlevel 1 goto error

echo [5/5] Installing remaining packages...
pip install "openai>=1.12.0" "httpx>=0.26.0" "aiohttp>=3.10.0" python-json-logger==2.0.7 python-dateutil==2.8.2 pytz==2024.1 apscheduler==3.10.4 websockets==12.0 pytest==7.4.4 pytest-asyncio==0.23.3
if errorlevel 1 goto error

echo.
echo ========================================
echo All dependencies installed successfully!
echo ========================================
goto end

:error
echo.
echo ERROR: Installation failed at one of the steps
exit /b 1

:end

