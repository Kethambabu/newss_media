# News API Integration Testing Guide

## Overview

This guide explains how to test the News API integration in the Fact Checker Agent. This enhancement allows the system to verify recent news claims by searching external News APIs, even when the pretrained LLM doesn't have knowledge of recent events.

## What Was Implemented

### 1. News API Search Methods
- **`NewsAPIClient.search_by_query()`**: Added query-based search to NewsAPI.org
- **`NewsDataClient.search_by_query()`**: Added query-based search to NewsData.io (fallback)

### 2. Fact Checker Enhancements
- **`_extract_keywords()`**: Extracts relevant keywords from claims for News API search
- **`_search_news_api()`**: Searches external News APIs for fresh articles
- **Enhanced `_search_similar_claims()`**: Now searches:
  1. Pinecone (internal database)
  2. News API (external fresh news) ⭐ NEW
  3. MySQL database (fallback)

### 3. Cross-Reference Enhancement
- Updated `_check_cross_reference()` to prioritize News API results
- Updated `_prepare_sources()` to include News API sources in verification results

## Prerequisites

1. **Environment Variables**: Ensure your `.env` file has:
   ```env
   NEWS_API_KEY=your_newsapi_org_key
   NEWS_DATA_API_KEY=your_newsdata_io_key  # Optional, fallback
   ```

2. **Dependencies**: All required packages should be installed:
   ```bash
   pip install -r requirements.txt
   ```

3. **Database**: MySQL and Pinecone should be initialized (optional for basic tests)

## Testing Methods

### Method 1: Automated Test Script (Recommended)

Run the comprehensive test suite:

```bash
cd backend
python test_news_api_verification.py
```

**What it tests:**
1. ✅ Keyword extraction from claims
2. ✅ News API search functionality
3. ✅ Fact Checker integration with News API
4. ✅ Existing functionality preservation
5. ✅ API endpoint verification (if server is running)

**Expected Output:**
```
================================================================================
  NEWS API INTEGRATION TEST SUITE
  Testing News API search in Fact Checker Agent
================================================================================

================================================================================
  Test 1: Keyword Extraction
================================================================================
  Article: Narendra Modi is married to a girl
  Extracted Keywords: ['modi', 'narendra', 'married', 'girl', 'prime', 'minister']
  ✅ Keyword extraction works correctly

✅ PASS: Keyword Extraction

================================================================================
  Test 2: News API Search
================================================================================
  Testing News API search for: 'Narendra Modi'
  Testing NewsAPI.org search...
  ✅ NewsAPI search returned 10 articles
     Sample article: Latest updates on Narendra Modi's policies...

✅ PASS: News API Search

================================================================================
  Test 3: Fact Checker with News API Integration
================================================================================
  Testing verification for: 'Narendra Modi is married to a girl'
  This should search:
    1. Pinecone (internal database)
    2. News API (external fresh news) ← NEW
    3. MySQL database (fallback)

  ✅ Search completed
     Total similar articles found: 15
     - From Pinecone: 2
     - From News API: 10 ← NEW
     - From Database: 3

  ✅ News API integration working! Found 10 fresh articles

✅ PASS: Fact Checker with News API

================================================================================
  TEST SUMMARY
================================================================================
  ✅ PASS: Keyword Extraction
  ✅ PASS: News API Search
  ✅ PASS: Fact Checker with News API
  ✅ PASS: Existing Functionality
  ✅ PASS: API Endpoint

  Total: 5
  Passed: 5
  Failed: 0

  🎉 ALL TESTS PASSED!
```

### Method 2: Manual API Testing

#### Step 1: Start the FastAPI Server

```bash
cd backend
python -m uvicorn app.main:app --reload
```

#### Step 2: Test Verification Endpoint

**Test with fake recent news:**

```bash
curl -X POST "http://localhost:8000/api/v1/news/verify" \
  -H "Content-Type: application/json" \
  -d '{
    "type": "text",
    "content": "Narendra Modi is married to a girl. This is breaking news about the Indian Prime Minister."
  }'
```

**Expected Response:**

```json
{
  "id": "verification_123",
  "score": 25,
  "verdict": "fake",
  "summary": "This claim appears to be false. Cross-referencing with recent news sources shows no evidence of this event.",
  "factors": {
    "source_reputation": 5,
    "cross_reference": 10,
    "author_verification": 0,
    "fact_consistency": 5,
    "emotional_language": 5
  },
  "sources": [
    {
      "name": "Fresh News - NewsAPI.org",
      "url": "https://example.com/news/article1",
      "relevance": "high",
      "type": "external"
    },
    {
      "name": "Fresh News - NewsData.io",
      "url": "https://example.com/news/article2",
      "relevance": "high",
      "type": "external"
    },
    ...
  ],
  "created_at": "2024-01-15T10:30:00Z"
}
```

**Key Points:**
- ✅ Sources should include entries with `"name": "Fresh News - ..."` (from News API)
- ✅ `"type": "external"` indicates News API sources
- ✅ Verdict should be "fake" or "suspicious" for false claims
- ✅ Cross-reference score should reflect News API findings

#### Step 3: Test with Real Recent News

```bash
curl -X POST "http://localhost:8000/api/v1/news/verify" \
  -H "Content-Type: application/json" \
  -d '{
    "type": "text",
    "content": "OpenAI releases GPT-5 with advanced reasoning capabilities"
  }'
```

**Expected:**
- System should find related articles from News API
- Verdict should be based on cross-referencing with real news
- Sources should include both database and News API results

### Method 3: Python Script Testing

Create a test script:

```python
import asyncio
from app.agents.fact_checker import fact_checker_agent
from app.services.news_api_client import news_api_client

# Initialize
news_api_client.initialize()
fact_checker_agent.initialize()

# Test claim
claim = {
    "title": "Narendra Modi is married to a girl",
    "content": "Breaking news about Indian Prime Minister...",
    "source": "Fake Source"
}

# Search for similar claims
similar_articles = fact_checker_agent._search_similar_claims(claim)

# Check results
news_api_articles = [a for a in similar_articles if a.get("from_news_api")]
print(f"Found {len(news_api_articles)} articles from News API")

for article in news_api_articles[:3]:
    print(f"- {article['title']}")
    print(f"  Source: {article['source']}")
    print(f"  URL: {article.get('url', 'N/A')}")
```

## Test Scenarios

### Scenario 1: Recent Fake News (Not in Database)

**Input:**
```
"Narendra Modi is married to a girl"
```

**Expected Behavior:**
1. ✅ Extracts keywords: ["modi", "narendra", "married", "girl"]
2. ✅ Searches Pinecone → No matches (if not in database)
3. ✅ Searches News API → Finds real articles about "Narendra Modi"
4. ✅ Compares claim with real news → Detects it's fake
5. ✅ Returns verdict: "fake" with News API sources as evidence

### Scenario 2: Recent Real News

**Input:**
```
"OpenAI announces GPT-5 with new features"
```

**Expected Behavior:**
1. ✅ Searches News API for "OpenAI GPT-5"
2. ✅ Finds matching articles from News API
3. ✅ Cross-references claim with real news
4. ✅ Returns verdict: "verified" or "likely_true" with sources

### Scenario 3: News API Failure (Graceful Fallback)

**Expected Behavior:**
1. ✅ If News API fails (rate limit, API key issue):
   - System continues with Pinecone/MySQL search
   - No errors thrown
   - Verification still works (just without News API sources)
2. ✅ Logs warning but doesn't crash

### Scenario 4: Existing Functionality Preservation

**Input:**
```
"Technology advances in AI"
```

**Expected Behavior:**
1. ✅ Works exactly as before
2. ✅ News API search is optional enhancement
3. ✅ All existing features still work

## Verification Checklist

After running tests, verify:

- [ ] ✅ Keyword extraction works correctly
- [ ] ✅ News API search returns articles (if API keys configured)
- [ ] Fact Checker integrates News API results
- [ ] ✅ Cross-reference includes News API sources
- [ ] ✅ Verification results show News API sources
- [ ] ✅ System handles News API failures gracefully
- [ ] ✅ Existing functionality still works
- [ ] ✅ API endpoints return News API sources
- [ ] ✅ No errors in logs (except expected warnings)

## Troubleshooting

### Issue: "News API not initialized"

**Solution:**
- Check `.env` file has `NEWS_API_KEY` set
- Verify API key is valid
- Check network connectivity

### Issue: "No News API results found"

**Possible Causes:**
- Rate limit exceeded (wait and retry)
- API key invalid or expired
- No articles match the keywords
- Network issues

**Solution:**
- Check API key validity
- Wait for rate limit reset
- Verify keywords are being extracted correctly
- Check News API service status

### Issue: "News API search fails but system crashes"

**This should NOT happen** - the system is designed to handle failures gracefully.

**If it does:**
- Check error handling in `_search_news_api()` method
- Verify try-except blocks are in place
- Check logs for specific error

### Issue: "Existing functionality broken"

**This should NOT happen** - News API is optional.

**If it does:**
- Check that `_search_similar_claims()` still works without News API
- Verify fallback logic is working
- Check that Pinecone/MySQL search still works

## Expected Performance

- **Keyword Extraction**: < 100ms
- **News API Search**: 1-3 seconds (depends on API response time)
- **Full Verification**: 5-15 seconds (includes LLM processing)
- **Graceful Failure**: < 50ms (if News API fails)

## Success Criteria

✅ **All tests pass**  
✅ **News API integration works**  
✅ **Existing functionality preserved**  
✅ **Graceful error handling**  
✅ **Sources include News API results**  
✅ **System handles failures without crashing**

## Next Steps

After successful testing:

1. ✅ Deploy to staging environment
2. ✅ Monitor News API usage and costs
3. ✅ Set up rate limit monitoring
4. ✅ Configure alerts for API failures
5. ✅ Document API key rotation process

---

**Last Updated**: 2024-01-15  
**Version**: 1.0

