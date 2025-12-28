# Quick Start Guide

## Phase 1.1 Setup - Project Structure

This guide will help you set up the backend project structure.

## Prerequisites

- Python 3.10 or higher
- pip (Python package manager)
- MySQL 8.0+ (for later phases)

## Step 1: Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

## Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 3: Configure Environment

1. Copy the example environment file:
   ```bash
   # Windows
   copy .env.example .env
   
   # Linux/Mac
   cp .env.example .env
   ```

2. Edit `.env` file and add your API keys:
   - Pinecone API Key
   - OpenRouter API Key
   - News API keys (NewsAPI.org, NewsData.io)
   - MySQL connection details

## Step 4: Verify Setup

Run the setup script to verify everything is configured:

```bash
python setup.py
```

## Step 5: Test the Application

Start the FastAPI server:

```bash
python -m app.main
```

Or using uvicorn directly:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Verify Installation

1. Check health endpoint:
   ```bash
   curl http://localhost:8000/health
   ```

2. Check root endpoint:
   ```bash
   curl http://localhost:8000/
   ```

3. View API documentation (if DEBUG=True):
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

## Project Structure

```
backend/
├── app/
│   ├── main.py              # FastAPI application
│   ├── config.py            # Configuration
│   ├── database/            # Database models and connection
│   ├── agents/              # AutoGen agents (to be implemented)
│   ├── services/            # External service clients (to be implemented)
│   ├── api/                 # API routes and schemas
│   ├── utils/               # Utility functions
│   └── tasks/               # Background tasks
├── .env.example             # Environment variables template
├── requirements.txt         # Python dependencies
└── README.md                # Full documentation
```

## Common Issues

### Issue: Module not found
**Solution**: Make sure you're in the backend directory and virtual environment is activated.

### Issue: Import errors
**Solution**: Install all dependencies: `pip install -r requirements.txt`

### Issue: Port already in use
**Solution**: Change the port in `.env` file or kill the process using port 8000.

## Next Steps

After completing Phase 1.1, proceed to:
- Phase 1.2: Database Setup
- Phase 1.3: Pinecone Setup
- Phase 1.4: OpenRouter Integration

## Getting Help

- Check `README.md` for detailed documentation
- Review `IMPLEMENTATION_PLAN.md` for the complete implementation plan
- Check logs in `logs/app.log` for error messages

