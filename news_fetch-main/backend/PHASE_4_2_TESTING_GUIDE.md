# Phase 4.2: Article Processing Pipeline - Testing Guide

## Overview

Phase 4.2 implements a complete article processing pipeline with the following features:

1. **Complete Workflow**: 8-step processing pipeline
2. **Parallel Processing**: Agents process articles concurrently
3. **Progress Tracking**: Real-time progress updates
4. **Retry Mechanism**: Automatic retries with exponential backoff
5. **Error Handling**: Graceful error handling at each stage
6. **WebSocket Notifications**: Real-time updates to frontend
7. **Batch Processing**: Process multiple articles efficiently

## Implementation Details

### Processing Pipeline Steps

1. **Fetch Article** - Article received from scheduler or API
2. **Check Duplicates** - Verify article doesn't already exist (Pinecone)
3. **Generate Embedding** - Create vector embedding for semantic search
4. **Store Embedding** - Save embedding in Pinecone
5. **Process with Agents** - Run through all analysis agents in parallel:
   - Credibility Analyzer
   - Sentiment Analyzer
   - Category Classifier
   - Breaking News Detector
6. **Aggregate Results** - Combine all agent results
7. **Store in Database** - Save article and analysis to MySQL
8. **Update Trends** - Update trend analysis
9. **WebSocket Notification** - Push update to frontend

### Key Files

- `backend/app/tasks/article_processor.py` - Main pipeline implementation
- `backend/app/tasks/scheduler.py` - Updated to use new pipeline
- `backend/app/main.py` - Added processing API endpoints
- `backend/test_phase_4_2_pipeline.py` - Comprehensive test suite

## Testing Instructions

### Prerequisites

1. **Backend Server Running**: Start the FastAPI server
   ```bash
   cd backend
   python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

2. **Database**: Ensure MySQL database is running and migrations are applied

3. **Services**: Verify all services are initialized:
   - Pinecone (for embeddings and duplicate detection)
   - OpenRouter (for LLM agents)
   - MySQL (for article storage)

### Automated Testing

Run the comprehensive test suite:

```bash
cd backend
python test_phase_4_2_pipeline.py
```

**Expected Output:**

```
================================================================================
  PHASE 4.2: ARTICLE PROCESSING PIPELINE - TEST SUITE
================================================================================

================================================================================
Running: Single Article Processing
================================================================================
  Progress: 10% - Stage: duplicate_checked
  Progress: 20% - Stage: embedding_generated
  ...
  ✅ Article processed successfully: <article_id>
  ✅ Stages completed: 9
  ✅ Duration: 5.23 seconds
  ✅ All expected stages completed
  ✅ Results structure verified

✅ PASS: Single Article Processing

================================================================================
Running: Duplicate Detection
================================================================================
  ✅ First article processed: <article_id>
  ✅ Duplicate detected: 0.95 similarity

✅ PASS: Duplicate Detection

... (more tests)

================================================================================
  TEST SUMMARY
================================================================================
  ✅ PASS: Single Article Processing
  ✅ PASS: Duplicate Detection
  ✅ PASS: Batch Processing
  ✅ PASS: Progress Tracking
  ✅ PASS: API Endpoints
  ✅ PASS: Database Verification
  ✅ PASS: Error Handling

  Total: 7
  Passed: 7
  Failed: 0

  🎉 ALL TESTS PASSED!
```

### Manual Testing

#### 1. Test Single Article Processing via API

```bash
curl -X POST "http://localhost:8000/api/v1/system/processing/process" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test Article",
    "content": "This is a test article for Phase 4.2.",
    "summary": "Test summary",
    "source": "Test Source",
    "category": "technology",
    "article_url": "https://example.com/test",
    "published_at": "2025-01-01T12:00:00Z"
  }'
```

**Expected Response:**
```json
{
  "success": true,
  "article_id": "<uuid>",
  "results": {
    "credibility": {...},
    "sentiment": {...},
    "category": {...},
    "breaking_news": {...}
  },
  "status": {
    "current_stage": "completed",
    "progress_percentage": 100,
    "stages_completed": [...],
    "duration_seconds": 5.23
  }
}
```

#### 2. Check Processing Status

```bash
curl "http://localhost:8000/api/v1/system/processing/status/<article_id>"
```

**Expected Response:**
```json
{
  "article_id": "<uuid>",
  "current_stage": "completed",
  "stages_completed": [
    "duplicate_checked",
    "embedding_generated",
    "embedding_stored",
    "agents_processing",
    "results_aggregated",
    "stored_in_db",
    "trends_updated",
    "websocket_notified",
    "completed"
  ],
  "progress_percentage": 100,
  "duration_seconds": 5.23,
  "success": true
}
```

#### 3. Test Batch Processing

```bash
curl -X POST "http://localhost:8000/api/v1/system/processing/process-batch?max_concurrent=3" \
  -H "Content-Type: application/json" \
  -d '[
    {
      "title": "Article 1",
      "content": "Content 1",
      "source": "Source 1",
      "category": "technology"
    },
    {
      "title": "Article 2",
      "content": "Content 2",
      "source": "Source 2",
      "category": "business"
    }
  ]'
```

**Expected Response:**
```json
{
  "total": 2,
  "successful": 2,
  "failed": 0,
  "duplicates": 0,
  "results": [...],
  "successful_articles": [...],
  "failed_articles": [],
  "duplicate_articles": []
}
```

#### 4. Test Duplicate Detection

Process the same article twice:

```bash
# First time - should succeed
curl -X POST "http://localhost:8000/api/v1/system/processing/process" \
  -H "Content-Type: application/json" \
  -d '{...}'

# Second time - should detect duplicate
curl -X POST "http://localhost:8000/api/v1/system/processing/process" \
  -H "Content-Type: application/json" \
  -d '{...}'
```

**Expected Response (second call):**
```json
{
  "success": false,
  "article_id": "<uuid>",
  "reason": "duplicate",
  "duplicate_info": {
    "score": 0.95,
    "article_id": "<original_article_id>"
  }
}
```

#### 5. Monitor WebSocket Notifications

Connect to WebSocket endpoint and watch for notifications:

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/news/stream');

ws.onmessage = (event) => {
  const message = JSON.parse(event.data);
  if (message.type === 'new_article') {
    console.log('New article processed:', message.data);
  }
  if (message.type === 'breaking_news') {
    console.log('Breaking news:', message.data);
  }
};
```

#### 6. Verify Database Storage

Check that articles are stored correctly:

```sql
SELECT 
    id, 
    title, 
    credibility_score, 
    sentiment, 
    category, 
    is_breaking,
    is_trending,
    created_at
FROM articles
ORDER BY created_at DESC
LIMIT 10;
```

**Expected:** Articles should have:
- `credibility_score` set (0-100)
- `sentiment` set (positive/neutral/negative)
- `category` set
- `is_breaking` set (true/false)
- `is_trending` set (true/false)

## Expected Outputs

### Successful Processing

1. **Article ID**: Unique identifier for the processed article
2. **Analysis Results**: Complete results from all agents
3. **Database Record**: Article stored with all analysis fields populated
4. **Pinecone Embedding**: Vector embedding stored for semantic search
5. **WebSocket Notification**: Real-time update sent to connected clients
6. **Processing Status**: Complete status with all stages tracked

### Processing Stages

Each article goes through these stages (tracked in status):

1. `fetched` - Article received
2. `duplicate_checked` - Duplicate check completed
3. `embedding_generated` - Embedding created
4. `embedding_stored` - Embedding saved to Pinecone
5. `agents_processing` - Agents analyzing article
6. `results_aggregated` - Results combined
7. `stored_in_db` - Saved to MySQL
8. `trends_updated` - Trends updated
9. `websocket_notified` - Frontend notified
10. `completed` - Processing finished

### Error Handling

The pipeline handles errors gracefully:

- **Duplicate Articles**: Returns success=false with reason="duplicate"
- **Processing Failures**: Retries up to 3 times with exponential backoff
- **Database Errors**: Logs error and returns failure status
- **Agent Failures**: Retries agent processing, continues if possible
- **WebSocket Failures**: Logs warning but doesn't fail entire pipeline

## Performance Metrics

Expected performance for a single article:

- **Total Time**: 3-10 seconds (depending on agent processing time)
- **Duplicate Check**: < 1 second
- **Embedding Generation**: 1-2 seconds
- **Agent Processing**: 2-5 seconds (parallel)
- **Database Storage**: < 1 second
- **WebSocket Notification**: < 0.1 seconds

Batch processing (5 articles, max_concurrent=3):

- **Total Time**: 5-15 seconds
- **Throughput**: ~0.3-1 articles/second

## Troubleshooting

### Issue: Processing fails immediately

**Check:**
1. Are all services initialized? (Pinecone, OpenRouter, MySQL)
2. Are environment variables set correctly?
3. Check logs for specific error messages

**Solution:**
```bash
# Check service status
curl http://localhost:8000/health

# Check logs
tail -f logs/app.log
```

### Issue: Duplicate detection not working

**Check:**
1. Is Pinecone initialized?
2. Are embeddings being generated?
3. Check Pinecone connection

**Solution:**
```python
from app.services.pinecone_service import pinecone_service
print(f"Pinecone initialized: {pinecone_service._initialized}")
```

### Issue: WebSocket notifications not received

**Check:**
1. Are WebSocket connections active?
2. Check WebSocket manager logs
3. Verify connection manager is broadcasting

**Solution:**
```bash
# Check WebSocket connections
curl "http://localhost:8000/api/v1/system/processing/status"
```

### Issue: Database storage fails

**Check:**
1. Is MySQL running?
2. Are database migrations applied?
3. Check database connection

**Solution:**
```bash
# Test database connection
python -c "from app.database.connection import get_db; print('DB OK')"
```

## Next Steps

After Phase 4.2 is complete and tested:

1. **Phase 4.3**: Trend Update Scheduler
2. **Phase 4.4**: Database Maintenance Tasks
3. **Phase 5**: Frontend Integration

## Summary

Phase 4.2 provides a robust, production-ready article processing pipeline with:

✅ Complete 8-step workflow  
✅ Parallel agent processing  
✅ Progress tracking  
✅ Retry mechanisms  
✅ Error handling  
✅ WebSocket notifications  
✅ Batch processing support  
✅ Comprehensive testing  

All tests should pass, and the pipeline should handle articles reliably with proper error recovery and progress tracking.

