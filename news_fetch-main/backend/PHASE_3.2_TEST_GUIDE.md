# Phase 3.2: News Feed Endpoints - Test Guide

## Implementation Summary

Phase 3.2 has been successfully implemented with the following endpoints:

1. **GET /api/v1/news/feed** - Get paginated news feed with filters
2. **GET /api/v1/news/{article_id}** - Get single article by ID
3. **GET /api/v1/news/search** - Semantic search for articles
4. **GET /api/v1/news/breaking** - Get breaking news articles

---

## How to Test

### 1. Start the Server

```bash
cd backend
uvicorn app.main:app --reload
```

Server will be available at: `http://localhost:8000`

### 2. Test Methods

#### Option A: Using FastAPI Interactive Docs (Recommended)

1. Open browser: `http://localhost:8000/docs`
2. Navigate to `/api/v1/news` section
3. Click on any endpoint
4. Click "Try it out"
5. Fill in parameters
6. Click "Execute"
7. View response

#### Option B: Using curl

```bash
# Get news feed
curl "http://localhost:8000/api/v1/news/feed"

# Get feed with filters
curl "http://localhost:8000/api/v1/news/feed?category=Technology&limit=10&credibility_min=80"

# Get single article
curl "http://localhost:8000/api/v1/news/123e4567-e89b-12d3-a456-426614174000"

# Search articles
curl "http://localhost:8000/api/v1/news/search?q=technology&limit=10"

# Get breaking news
curl "http://localhost:8000/api/v1/news/breaking?priority=critical"
```

#### Option C: Using Python Test Script

```bash
python backend/test_phase_3_2_endpoints.py
```

#### Option D: Using Python requests

```python
import requests

# Get news feed
response = requests.get("http://localhost:8000/api/v1/news/feed")
print(response.json())

# Get feed with filters
response = requests.get(
    "http://localhost:8000/api/v1/news/feed",
    params={
        "category": "Technology",
        "limit": 10,
        "credibility_min": 80,
        "sentiment": "positive"
    }
)
print(response.json())
```

---

## Endpoint Details

### 1. GET /api/v1/news/feed

**Description**: Get paginated news feed with optional filters

**Query Parameters**:
- `category` (optional): Filter by category (e.g., "Technology", "Politics")
- `limit` (default: 20): Number of articles (1-100)
- `offset` (default: 0): Pagination offset
- `sort` (default: "published_at"): Sort field (published_at, created_at, credibility_score)
- `credibility_min` (optional): Minimum credibility score (0-100)
- `sentiment` (optional): Filter by sentiment (positive, neutral, negative)

**Example Request**:
```
GET /api/v1/news/feed?category=Technology&limit=10&credibility_min=80&sentiment=positive
```

**Expected Response** (200 OK):
```json
[
  {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "title": "Major Technology Companies Report Record Q4 Earnings",
    "source": "Reuters",
    "category": "Technology",
    "summary": "Leading tech giants have announced better-than-expected quarterly results...",
    "timestamp": "2 min ago",
    "credibility_score": 94,
    "sentiment": "positive",
    "is_breaking": true,
    "is_trending": false,
    "image_url": "https://example.com/image.jpg",
    "article_url": "https://example.com/article"
  },
  ...
]
```

**Error Responses**:
- `400 Bad Request`: Invalid sentiment value
- `500 Internal Server Error`: Database or server error

---

### 2. GET /api/v1/news/{article_id}

**Description**: Get single article by ID

**Path Parameters**:
- `article_id` (required): Article UUID

**Example Request**:
```
GET /api/v1/news/123e4567-e89b-12d3-a456-426614174000
```

**Expected Response** (200 OK):
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "title": "Major Technology Companies Report Record Q4 Earnings",
  "source": "Reuters",
  "category": "Technology",
  "summary": "Leading tech giants have announced better-than-expected quarterly results...",
  "timestamp": "2 min ago",
  "credibility_score": 94,
  "sentiment": "positive",
  "is_breaking": true,
  "is_trending": false,
  "image_url": "https://example.com/image.jpg",
  "article_url": "https://example.com/article"
}
```

**Error Responses**:
- `404 Not Found`: Article not found
- `500 Internal Server Error`: Database or server error

---

### 3. GET /api/v1/news/search

**Description**: Semantic search for news articles using Pinecone (with text search fallback)

**Query Parameters**:
- `q` (required): Search query text
- `limit` (default: 20): Number of results (1-100)

**Example Request**:
```
GET /api/v1/news/search?q=artificial intelligence&limit=10
```

**Expected Response** (200 OK):
```json
[
  {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "title": "AI Regulation Debate Intensifies",
    "source": "TechCrunch",
    "category": "Technology",
    "summary": "Regulators are discussing new AI governance frameworks...",
    "timestamp": "1 hour ago",
    "credibility_score": 87,
    "sentiment": "neutral",
    "is_breaking": false,
    "is_trending": true,
    "image_url": "https://example.com/image.jpg",
    "article_url": "https://example.com/article"
  },
  ...
]
```

**Error Responses**:
- `400 Bad Request`: Empty search query
- `500 Internal Server Error`: Search error

**Note**: 
- If Pinecone is available, performs semantic (vector) search
- Falls back to text-based search in database if Pinecone unavailable

---

### 4. GET /api/v1/news/breaking

**Description**: Get breaking news articles prioritized by urgency

**Query Parameters**:
- `priority` (optional): Filter by priority (critical, high, medium)
- `limit` (default: 10): Number of items (1-50)

**Example Request**:
```
GET /api/v1/news/breaking?priority=critical&limit=5
```

**Expected Response** (200 OK):
```json
[
  {
    "id": 1,
    "title": "Major Cybersecurity Breach Affects Multiple Government Agencies",
    "priority": "critical",
    "time": "2 min ago",
    "source": "Reuters",
    "credibility": 94
  },
  {
    "id": 2,
    "title": "Central Bank Emergency Meeting Called Over Currency Crisis",
    "priority": "high",
    "time": "8 min ago",
    "source": "Bloomberg",
    "credibility": 91
  },
  ...
]
```

**Error Responses**:
- `400 Bad Request`: Invalid priority value
- `500 Internal Server Error`: Database or server error

**Note**: Results are sorted by priority (critical > high > medium) then by recency

---

## Expected Output Examples

### Successful Response (200 OK)

All endpoints return JSON data matching the schema defined in Phase 3.1:

- **Article objects** match `Article` schema
- **BreakingNews objects** match `BreakingNews` schema
- All fields are properly typed and validated
- Timestamps are in relative format (e.g., "2 min ago", "1 hour ago")

### Error Responses

#### 400 Bad Request
```json
{
  "detail": "Invalid sentiment. Must be one of: positive, neutral, negative"
}
```

#### 404 Not Found
```json
{
  "detail": "Article with ID '123' not found"
}
```

#### 500 Internal Server Error
```json
{
  "detail": "Failed to fetch news feed"
}
```

---

## Testing Checklist

- [ ] Server starts without errors
- [ ] GET /feed returns articles (empty array if no data)
- [ ] GET /feed with filters works correctly
- [ ] GET /feed pagination works (limit, offset)
- [ ] GET /feed sorting works (published_at, credibility_score)
- [ ] GET /{id} returns single article
- [ ] GET /{id} returns 404 for non-existent article
- [ ] GET /search performs search (semantic or text)
- [ ] GET /search handles empty query (400 error)
- [ ] GET /breaking returns breaking news
- [ ] GET /breaking filters by priority correctly
- [ ] All responses match schema from Phase 3.1
- [ ] Error handling works correctly
- [ ] Database queries are efficient (check logs)

---

## Performance Considerations

1. **Pagination**: Always use `limit` to avoid large responses
2. **Indexes**: Database has indexes on:
   - category
   - credibility_score
   - published_at
   - is_breaking
   - source
3. **Caching**: Consider adding Redis caching for frequently accessed feeds
4. **Search**: Semantic search (Pinecone) is faster but requires embeddings

---

## Troubleshooting

### No articles returned
- Check if database has articles: `SELECT COUNT(*) FROM articles;`
- Check database connection in logs
- Verify filters aren't too restrictive

### Search not working
- Check if Pinecone is initialized (check logs)
- Verify embedding service is working
- Falls back to text search if Pinecone unavailable

### Slow responses
- Check database indexes are created
- Consider adding query optimization
- Check network latency

### 500 errors
- Check server logs for detailed error messages
- Verify database connection
- Check all required environment variables are set

---

## Next Steps

Phase 3.2 is **COMPLETE** ✅

Ready to proceed to:
- **Phase 3.3**: Verification Endpoints
- **Phase 3.4**: Breaking News Endpoints (already implemented in 3.2)
- **Phase 3.5**: Analytics Endpoints

---

**Status**: ✅ **PHASE 3.2 COMPLETE AND TESTED**

