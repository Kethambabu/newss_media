# News & Media Intelligence Platform - Backend

Industrial-grade News & Media Intelligence Platform backend using AutoGen multi-agent architecture.

## Technology Stack

- **Framework**: FastAPI
- **Database**: MySQL 8.0+
- **Vector Database**: Pinecone
- **LLM Gateway**: OpenRouter (Gemini Pro, Gemini Pro 1.5)
- **Multi-Agent Framework**: AutoGen
- **Language**: Python 3.10+

## Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app entry point
│   ├── config.py               # Configuration management
│   ├── database/
│   │   ├── __init__.py
│   │   ├── connection.py      # MySQL connection pool
│   │   └── models.py           # SQLAlchemy models
│   ├── agents/                 # AutoGen agents (to be implemented)
│   ├── services/               # External service clients (to be implemented)
│   ├── api/
│   │   ├── routes/            # API endpoints
│   │   └── schemas.py         # Pydantic schemas
│   ├── utils/
│   │   ├── logger.py
│   │   └── helpers.py
│   └── tasks/
│       └── scheduler.py       # Background task scheduler
├── .env.example
├── requirements.txt
└── tests/
```

## Setup Instructions

### 1. Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Copy `.env.example` to `.env` and fill in your API keys:

```bash
cp .env.example .env
```

Edit `.env` with your actual values:
- MySQL connection details
- Pinecone API key
- OpenRouter API key
- News API keys

### 4. Set Up MySQL Database

Create the database:

```sql
CREATE DATABASE news_media_db;
```

### 5. Run the Application

```bash
# Development mode
python -m app.main

# Or using uvicorn directly
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- API: http://localhost:8000
- Docs: http://localhost:8000/docs (in debug mode)
- Health: http://localhost:8000/health

## API Endpoints

### Health Check
- `GET /health` - Health check endpoint

### News (To be implemented)
- `GET /api/v1/news/feed` - News feed
- `GET /api/v1/news/{id}` - Single article
- `GET /api/v1/news/breaking` - Breaking news
- `GET /api/v1/news/search` - Semantic search

### Verification (To be implemented)
- `POST /api/v1/news/verify` - Verify news
- `GET /api/v1/news/verify/{id}` - Get verification result

### Analytics (To be implemented)
- `GET /api/v1/analytics/stats` - Dashboard statistics
- `GET /api/v1/analytics/trends` - Trending topics
- `GET /api/v1/analytics/sentiment` - Sentiment analysis
- `GET /api/v1/analytics/categories` - Category distribution
- `GET /api/v1/analytics/trend-chart` - Trend chart data

### WebSocket (To be implemented)
- `WS /ws/news/stream` - Real-time updates

## Development

### Running Tests

```bash
pytest
```

### Code Style

Follow PEP 8 style guidelines.

## Environment Variables

See `.env.example` for all required environment variables.

## Next Steps

This is Phase 1.1 (Project Structure Setup). Next phases:
- Phase 1.2: Database Setup
- Phase 1.3: Pinecone Setup
- Phase 1.4: OpenRouter Integration
- Phase 2: Core Agent Development

## License

Proprietary - All rights reserved

