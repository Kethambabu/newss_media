# API Testing Guide - Phase 3.2

## Overview
This document provides comprehensive testing instructions and expected outputs for all Phase 3.2 API endpoints.

## Prerequisites
1. **Start the server:**
   ```bash
   cd backend
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

2. **Verify server is running:**
   ```bash
   curl http://localhost:8000/health
   ```
   Expected: `{"status": "healthy", "environment": "development"}`

3. **Database should be populated** with at least some test articles (can be empty for testing)

---

## API Endpoints Testing

### 1. GET /api/v1/news/feed

#### Basic Request
```bash
curl -X 'GET' 'http://localhost:8000/api/v1/news/feed' -H 'accept: application/json'
```

**Expected Output (200 OK):**
```json
[
  {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "title": "Article Title",
    "source": "Reuters",
    "category": "Technology",
    "summary": "Article summary text...",
    "image_url": "https://example.com/image.jpg",
    "article_url": "https://example.com/article",
    "timestamp": "2 min ago",
    "credibility_score": 94,
    "sentiment": "positive",
    "is_breaking": true,
    "is_trending": false
  }
]
```

**Empty Database Response:**
```json
[]
```

---

#### With Category Filter
```bash
curl -X 'GET' 'http://localhost:8000/api/v1/news/feed?category=Technology&limit=20&offset=0&sort=published_at' -H 'accept: application/json'
```

**Query Parameters:**
- `category` (optional): Filter by category (Technology, Politics, Sports, etc.)
- `limit` (optional, default: 20, min: 1, max: 100): Number of articles to return
- `offset` (optional, default: 0, min: 0): Pagination offset
- `sort` (optional, default: "published_at"): Sort field - `published_at`, `created_at`, or `credibility_score`
- `credibility_min` (optional): Minimum credibility score (0-100)
- `sentiment` (optional): Filter by sentiment - `positive`, `neutral`, or `negative`

**Expected Output (200 OK):**
```json
[
  {
    "id": "...",
    "title": "...",
    "category": "Technology",
    ...
  }
]
```

**Error Cases:**
- Invalid sentiment: `400 Bad Request` - `{"detail": "Invalid sentiment. Must be one of: positive, neutral, negative"}`
- Invalid sort field: `400 Bad Request` - `{"detail": "Invalid sort field. Must be one of: published_at, created_at, credibility_score"}`
- Limit out of range: `422 Validation Error` - Pydantic validation error

---

#### With All Filters
```bash
curl -X 'GET' 'http://localhost:8000/api/v1/news/feed?category=Technology&limit=10&offset=0&sort=credibility_score&credibility_min=80&sentiment=positive' -H 'accept: application/json'
```

**Expected Output (200 OK):**
Array of articles matching all criteria:
- Category = "Technology"
- Credibility score >= 80
- Sentiment = "positive"
- Sorted by credibility_score (descending)
- Limited to 10 results

---

#### Pagination Test
```bash
curl -X 'GET' 'http://localhost:8000/api/v1/news/feed?limit=5&offset=0' -H 'accept: application/json'
```

**Expected Output (200 OK):**
Array with maximum 5 articles

```bash
curl -X 'GET' 'http://localhost:8000/api/v1/news/feed?limit=5&offset=5' -H 'accept: application/json'
```

**Expected Output (200 OK):**
Next 5 articles (items 6-10)

---

### 2. GET /api/v1/news/search

#### Basic Search
```bash
curl -X 'GET' 'http://localhost:8000/api/v1/news/search?q=technology&limit=10' -H 'accept: application/json'
```

**Query Parameters:**
- `q` (required): Search query text
- `limit` (optional, default: 20, min: 1, max: 100): Number of results to return

**Expected Output (200 OK):**
```json
[
  {
    "id": "...",
    "title": "Technology Article Title",
    "summary": "...",
    ...
  }
]
```

**Note:** This endpoint tries semantic search with Pinecone first, then falls back to text-based search in the database if Pinecone is unavailable.

---

#### Error Cases
```bash
curl -X 'GET' 'http://localhost:8000/api/v1/news/search?q=' -H 'accept: application/json'
```

**Expected Output (400 Bad Request):**
```json
{
  "detail": "Search query cannot be empty"
}
```

---

### 3. GET /api/v1/news/breaking

#### Basic Request
```bash
curl -X 'GET' 'http://localhost:8000/api/v1/news/breaking' -H 'accept: application/json'
```

**Expected Output (200 OK):**
```json
[
  {
    "id": 1,
    "title": "Breaking News Title",
    "priority": "high",
    "time": "5 min ago",
    "source": "Reuters",
    "credibility": 95
  },
  {
    "id": 2,
    "title": "Another Breaking News",
    "priority": "medium",
    "time": "10 min ago",
    "source": "CNN",
    "credibility": 88
  }
]
```

**Empty Response (no breaking news):**
```json
[]
```

---

#### With Priority Filter
```bash
curl -X 'GET' 'http://localhost:8000/api/v1/news/breaking?priority=critical&limit=5' -H 'accept: application/json'
```

**Query Parameters:**
- `priority` (optional): Filter by priority - `critical`, `high`, or `medium`
- `limit` (optional, default: 10, min: 1, max: 50): Number of items to return

**Expected Output (200 OK):**
Array of breaking news items with priority = "critical"

**Error Cases:**
```bash
curl -X 'GET' 'http://localhost:8000/api/v1/news/breaking?priority=invalid' -H 'accept: application/json'
```

**Expected Output (400 Bad Request):**
```json
{
  "detail": "Invalid priority. Must be one of: critical, high, medium"
}
```

---

### 4. GET /api/v1/news/{article_id}

#### Get Single Article
```bash
curl -X 'GET' 'http://localhost:8000/api/v1/news/123e4567-e89b-12d3-a456-426614174000' -H 'accept: application/json'
```

**Expected Output (200 OK):**
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "title": "Article Title",
  "source": "Reuters",
  "category": "Technology",
  "summary": "Full article summary...",
  "image_url": "https://example.com/image.jpg",
  "article_url": "https://example.com/article",
  "timestamp": "2 min ago",
  "credibility_score": 94,
  "sentiment": "positive",
  "is_breaking": true,
  "is_trending": false
}
```

---

#### Error Cases
```bash
curl -X 'GET' 'http://localhost:8000/api/v1/news/non-existent-id-12345' -H 'accept: application/json'
```

**Expected Output (404 Not Found):**
```json
{
  "detail": "Article with ID 'non-existent-id-12345' not found"
}
```

---

## Error Response Codes

### 400 Bad Request
- Invalid query parameters
- Invalid enum values (sentiment, priority, sort field)
- Empty required parameters

**Example:**
```json
{
  "detail": "Invalid sentiment. Must be one of: positive, neutral, negative"
}
```

### 404 Not Found
- Article ID not found
- Resource doesn't exist

**Example:**
```json
{
  "detail": "Article with ID 'xxx' not found"
}
```

### 422 Validation Error
- Pydantic validation errors (e.g., limit out of range)

**Example:**
```json
{
  "detail": [
    {
      "loc": ["query", "limit"],
      "msg": "Input should be less than or equal to 100",
      "type": "value_error.number.not_le"
    }
  ]
}
```

### 500 Internal Server Error
- Database connection errors
- Query execution errors
- Data conversion errors

**Example:**
```json
{
  "detail": "Failed to fetch news feed"
}
```

### 503 Service Unavailable
- Database connection unavailable

**Example:**
```json
{
  "detail": "Database connection unavailable"
}
```

---

## Testing Checklist

- [ ] **GET /api/v1/news/feed** - Basic request returns 200
- [ ] **GET /api/v1/news/feed** - Category filter works
- [ ] **GET /api/v1/news/feed** - Pagination works (limit/offset)
- [ ] **GET /api/v1/news/feed** - Sorting works (published_at, created_at, credibility_score)
- [ ] **GET /api/v1/news/feed** - Credibility filter works
- [ ] **GET /api/v1/news/feed** - Sentiment filter works
- [ ] **GET /api/v1/news/feed** - Invalid sentiment returns 400
- [ ] **GET /api/v1/news/feed** - Invalid sort field returns 400
- [ ] **GET /api/v1/news/search** - Basic search returns 200
- [ ] **GET /api/v1/news/search** - Empty query returns 400
- [ ] **GET /api/v1/news/breaking** - Basic request returns 200
- [ ] **GET /api/v1/news/breaking** - Priority filter works
- [ ] **GET /api/v1/news/breaking** - Invalid priority returns 400
- [ ] **GET /api/v1/news/{article_id}** - Valid ID returns 200
- [ ] **GET /api/v1/news/{article_id}** - Invalid ID returns 404
- [ ] **Empty database** - All endpoints return empty arrays `[]` (not errors)

---

## Automated Testing

Run the automated test script:

```bash
python backend/test_api_endpoints.py
```

This script tests all endpoints with various parameters and provides detailed output.

---

## Notes

1. **Database Schema Compatibility:** The code handles missing `breaking_news_priority` column gracefully. If the column doesn't exist in your database, the endpoints will still work but priority filtering for breaking news will be skipped.

2. **Pinecone Integration:** The search endpoint tries Pinecone semantic search first. If Pinecone is not configured or unavailable, it automatically falls back to text-based database search.

3. **Route Ordering:** Routes are ordered correctly:
   - `/feed` (exact match)
   - `/breaking` (exact match)
   - `/search` (exact match)
   - `/{article_id}` (path parameter - must be last)

4. **Empty Database:** If your database is empty, all endpoints should return empty arrays `[]` with status 200, not errors.

---

## Troubleshooting

### Server returns 501 "Not implemented yet"
- **Solution:** Restart the server to pick up the latest code changes
- **Command:** Stop the server (Ctrl+C) and restart: `uvicorn app.main:app --reload`

### Database connection errors
- **Check:** Database is running and accessible
- **Check:** `.env` file has correct database credentials
- **Check:** Database schema matches expected structure

### Column not found errors
- **Solution:** The code uses `defer()` to handle missing columns gracefully
- **If persistent:** Check that your database schema matches `backend/database/schema.sql`

### Empty responses
- **Normal:** If database is empty, endpoints return `[]` (empty array)
- **To test:** Add some test articles to the database

---

## Expected Test Results Summary

When running `python backend/test_api_endpoints.py` with a properly configured server:

- ✅ All endpoints return 200 OK (or appropriate status codes)
- ✅ Filtering works correctly
- ✅ Pagination works correctly
- ✅ Sorting works correctly
- ✅ Error cases return appropriate status codes (400, 404, 422)
- ✅ Empty database returns empty arrays (not errors)
- ✅ Response schemas match expected structure

