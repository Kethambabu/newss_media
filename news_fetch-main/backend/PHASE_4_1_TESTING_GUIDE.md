# Phase 4.1: News Fetching Scheduler - Testing Guide

## Overview

Phase 4.1 implements scheduled news fetching that:
- Fetches news articles every 7 minutes automatically
- Fetches from multiple sources (NewsAPI.org and NewsData.io as fallback)
- Handles API rate limits
- Detects duplicates using Pinecone vector similarity
- Processes articles through the complete analysis pipeline
- Stores articles in MySQL database
- Includes comprehensive error handling and retry logic
- Logs all activities

## Implementation Details

### Files Modified/Created

1. **`backend/app/tasks/scheduler.py`**
   - Implemented `fetch_and_process_news()` async function
   - Implemented `schedule_news_fetching()` to schedule periodic fetches
   - Added scheduler statistics tracking
   - Integrated with coordinator for article processing

2. **`backend/app/main.py`**
   - Added scheduler startup on FastAPI startup event
   - Added scheduler shutdown on FastAPI shutdown event
   - Added API endpoints for scheduler status and manual trigger

3. **`backend/test_phase_4_1_scheduler.py`**
   - Comprehensive test script for Phase 4.1

## How to Test

### Prerequisites

1. Ensure all environment variables are set:
   - `NEWS_API_KEY` (NewsAPI.org API key)
   - `NEWS_DATA_API_KEY` (NewsData.io API key - optional, used as fallback)
   - `PINECONE_API_KEY`
   - `OPENROUTER_API_KEY`
   - MySQL database credentials

2. Ensure services are running:
   - MySQL database
   - Backend server (optional, for API testing)

### Method 1: Automated Test Script

Run the comprehensive test script:

```bash
cd backend
python test_phase_4_1_scheduler.py
```

**Expected Output:**

```
================================================================================
  Phase 4.1: News Fetching Scheduler - Test Suite
================================================================================
Started at: 2024-01-XX XX:XX:XX

================================================================================
  Test 1: Scheduler Initialization
================================================================================
✅ PASS: Scheduler started successfully
✅ PASS: Scheduler is running
   Scheduled jobs: 1
   - Scheduled News Fetching (ID: news_fetching)
     Next run: 2024-01-XX XX:XX:XX

================================================================================
  Test 2: Manual News Fetch (Small Batch)
================================================================================
Triggering manual fetch with 5 articles per category...
Categories: technology, business

Fetch Result:
  Status: success
✅ PASS: News fetch completed successfully
  Articles fetched: 10
  Articles processed: 8
  Duplicates skipped: 2
  Errors: 0
  Duration: 45.23 seconds

================================================================================
  Test 3: Duplicate Detection
================================================================================
Fetching articles (first time)...
  First fetch: 3 articles processed
Fetching articles again (should detect duplicates)...
  Second fetch: 0 articles processed
  Duplicates skipped: 3
✅ PASS: Duplicate detection working: 3 duplicates skipped

================================================================================
  Test 4: Scheduler Statistics
================================================================================
Scheduler Statistics:
  Running: True
  Fetching in progress: False
  Last fetch time: 2024-01-XX XX:XX:XX

Fetch Statistics:
  Total fetches: 3
  Successful: 3
  Failed: 0
  Articles fetched: 13
  Articles processed: 11
  Duplicates skipped: 2

✅ PASS: Statistics retrieved successfully

================================================================================
  Test 5: Database Verification
================================================================================
  Total articles in database: 15
  Articles with credibility scores: 12
  Articles with sentiment: 12
  Articles with category: 12

  Recent articles (last 5):
    - Major Technology Companies Report Record Q4 Earnings...
      ID: abc-123-def
      Credibility: 94
      Sentiment: positive
      Category: Technology

✅ PASS: Database verification completed

================================================================================
  Test Summary
================================================================================
Tests passed: 5/5
✅ PASS: All tests passed! ✅

Stopping scheduler...
✅ Scheduler stopped

Completed at: 2024-01-XX XX:XX:XX
================================================================================
```

### Method 2: Manual Testing via API

1. **Start the backend server:**
   ```bash
   cd backend
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

2. **Check scheduler status:**
   ```bash
   curl http://localhost:8000/api/v1/system/scheduler/status
   ```

   **Expected Response:**
   ```json
   {
     "is_running": true,
     "last_fetch_time": "2024-01-XX XX:XX:XX",
     "fetching_in_progress": false,
     "stats": {
       "total_fetches": 0,
       "successful_fetches": 0,
       "failed_fetches": 0,
       "articles_fetched": 0,
       "articles_processed": 0,
       "duplicates_skipped": 0,
       "errors": []
     },
     "scheduled_jobs": [
       {
         "id": "news_fetching",
         "name": "Scheduled News Fetching",
         "next_run_time": "2024-01-XX XX:XX:XX"
       }
     ]
   }
   ```

3. **Manually trigger a fetch:**
   ```bash
   curl -X POST "http://localhost:8000/api/v1/system/scheduler/trigger-fetch?max_articles=10" \
     -H "Content-Type: application/json"
   ```

   **Expected Response:**
   ```json
   {
     "status": "success",
     "articles_fetched": 10,
     "articles_processed": 8,
     "duplicates_skipped": 2,
     "errors": 0,
     "duration_seconds": 45.23,
     "fetch_errors": []
   }
   ```

### Method 3: Verify Automatic Scheduling

1. **Start the server and wait:**
   ```bash
   cd backend
   uvicorn app.main:app --reload
   ```

2. **Monitor logs:**
   The scheduler will automatically fetch news every 7 minutes. Watch the logs for:
   ```
   INFO: ================================================================================
   INFO: Starting scheduled news fetch
   INFO: Categories: All
   INFO: Max articles per category: 50
   INFO: ================================================================================
   INFO: Fetching articles for category: technology
   INFO: ✅ Fetched 50 articles for technology
   ...
   INFO: News fetch completed
   INFO: Duration: 120.45 seconds
   INFO: Articles fetched: 350
   INFO: Articles processed: 320
   INFO: Duplicates skipped: 30
   INFO: Errors: 0
   ```

3. **Check database:**
   ```sql
   SELECT COUNT(*) as total_articles FROM articles;
   SELECT COUNT(*) as analyzed_articles FROM articles WHERE credibility_score IS NOT NULL;
   ```

## Expected Behavior

### Successful Fetch

1. **Fetching Phase:**
   - Fetches articles from NewsAPI.org (or NewsData.io as fallback)
   - Handles rate limits automatically
   - Retries on failure (up to 3 attempts with exponential backoff)

2. **Duplicate Detection:**
   - Generates embeddings for each article
   - Checks Pinecone for similar articles (95% similarity threshold)
   - Skips duplicates

3. **Processing Phase:**
   - Stores article in MySQL database
   - Processes through coordinator workflow:
     - Source verification
     - Credibility analysis
     - Sentiment analysis
     - Category classification
     - Breaking news detection
     - Trend analysis
   - Updates article with analysis results

4. **Statistics:**
   - Tracks all fetch operations
   - Records success/failure rates
   - Monitors article counts and duplicates

### Error Handling

- **API Failures:** Retries up to 3 times with exponential backoff
- **Database Errors:** Logged and skipped, doesn't stop entire fetch
- **Processing Errors:** Individual article errors don't stop batch processing
- **Rate Limiting:** Automatically waits between requests

## Troubleshooting

### Issue: Scheduler not starting

**Symptoms:**
- No scheduled jobs in status endpoint
- No fetch logs appearing

**Solutions:**
1. Check logs for initialization errors
2. Verify APScheduler is installed: `pip install apscheduler==3.10.4`
3. Check if scheduler is being started in `main.py` startup event

### Issue: No articles being fetched

**Symptoms:**
- Fetch completes but `articles_fetched: 0`

**Solutions:**
1. Verify `NEWS_API_KEY` is set and valid
2. Check NewsAPI.org quota/limits
3. Verify network connectivity
4. Check logs for API error messages

### Issue: Duplicates not being detected

**Symptoms:**
- Same articles processed multiple times

**Solutions:**
1. Verify Pinecone is initialized
2. Check `PINECONE_API_KEY` is set
3. Verify embeddings are being generated
4. Check Pinecone index exists

### Issue: Articles not being processed

**Symptoms:**
- Articles stored but no analysis results

**Solutions:**
1. Verify coordinator is initialized
2. Check OpenRouter API key is set
3. Verify agents are registered with coordinator
4. Check logs for processing errors

## Performance Expectations

- **Fetch Time:** 30-120 seconds for 50-100 articles
- **Processing Time:** 2-5 seconds per article (parallel processing)
- **Duplicate Check:** < 1 second per article
- **Total Pipeline:** ~2-3 minutes for 50 articles

## Next Steps

After Phase 4.1 is verified:
- Phase 4.2: Article Processing Pipeline (enhancements)
- Phase 4.3: Trend Update Scheduler
- Phase 4.4: Database Maintenance Tasks

## Notes

- The scheduler runs every 7 minutes (configurable in `scheduler.py`)
- Only one fetch runs at a time (prevents concurrent fetches)
- Articles are processed asynchronously but stored synchronously
- Duplicate detection uses 95% similarity threshold (configurable)

