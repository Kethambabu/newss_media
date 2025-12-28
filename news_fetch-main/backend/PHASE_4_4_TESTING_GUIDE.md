# Phase 4.4: Database Maintenance Tasks - Testing Guide

## Overview

Phase 4.4 implements automated database maintenance tasks including:
- **Archive old articles** (optional, configurable)
- **Clean up old verification records** (default: 30 days)
- **Clean up old trend records** (default: 7 days)
- **Optimize database tables** (improves performance)

## Implementation Summary

### Files Created/Modified

1. **`backend/app/tasks/database_maintenance.py`** (NEW)
   - Main maintenance module with all cleanup functions
   - Handles enum conversion issues gracefully
   - Includes dry-run mode for safe testing

2. **`backend/app/tasks/scheduler.py`** (MODIFIED)
   - Added `schedule_database_maintenance()` function
   - Schedules maintenance to run daily at 2:00 AM

3. **`backend/app/main.py`** (MODIFIED)
   - Added API endpoints for manual maintenance triggers
   - Added maintenance status endpoint

4. **`backend/test_phase_4_4_maintenance.py`** (NEW)
   - Comprehensive test suite for all maintenance functions

## How to Test

### Method 1: Automated Test Script (Recommended)

Run the comprehensive test suite:

```bash
cd backend
python test_phase_4_4_maintenance.py
```

**Expected Output:**
```
================================================================================
  PHASE 4.4: DATABASE MAINTENANCE TASKS - TEST SUITE
================================================================================

  Test 1: Archive Old Articles
  ✅ PASS: Archive Old Articles

  Test 2: Cleanup Old Verifications
  ✅ PASS: Cleanup Old Verifications

  Test 3: Cleanup Old Trends
  ✅ PASS: Cleanup Old Trends

  Test 4: Optimize Database Tables
  ✅ PASS: Optimize Tables

  Test 5: Complete Maintenance Workflow
  ✅ PASS: Complete Maintenance

  Test 6: Maintenance Statistics
  ✅ PASS: Maintenance Statistics

  Test 7: API Endpoints
  ✅ PASS: API Endpoints

  TEST SUMMARY
  Total: 7
  Passed: 7
  Failed: 0

  🎉 ALL TESTS PASSED!
```

### Method 2: Manual Testing via API Endpoints

1. **Start the FastAPI server:**
   ```bash
   cd backend
   python -m uvicorn app.main:app --reload
   ```

2. **Check maintenance status:**
   ```bash
   curl http://localhost:8000/api/v1/system/maintenance/status
   ```

   **Expected Response:**
   ```json
   {
     "last_maintenance_time": "2025-12-27T09:33:01.211000+00:00",
     "maintenance_in_progress": false,
     "stats": {
       "total_runs": 2,
       "successful_runs": 1,
       "failed_runs": 0,
       "articles_archived": 3,
       "articles_deleted": 0,
       "verifications_cleaned": 3,
       "tables_optimized": 10,
       "errors": []
     }
   }
   ```

3. **Run maintenance in dry-run mode (safe, no changes):**
   ```bash
   curl -X POST "http://localhost:8000/api/v1/system/maintenance/run?dry_run=true&cleanup_verifications=true&verification_days=30&cleanup_trends=true&trend_days=7&optimize_tables=true"
   ```

   **Expected Response:**
   ```json
   {
     "status": "success",
     "start_time": "2025-12-27T10:00:00.000000+00:00",
     "dry_run": true,
     "tasks": {
       "cleanup_verifications": {
         "status": "dry_run",
         "verifications_found": 5,
         "cutoff_date": "2025-11-27T10:00:00.000000+00:00",
         "message": "Would delete 5 verification records"
       },
       "cleanup_trends": {
         "status": "dry_run",
         "trends_found": 3,
         "cutoff_date": "2025-12-20T10:00:00.000000+00:00",
         "message": "Would delete 3 trend records"
       },
       "optimize_tables": {
         "status": "success",
         "tables_optimized": 5,
         "tables": ["articles", "verifications", "verification_factors", "verification_sources", "trends"],
         "dry_run": true
       }
     },
     "end_time": "2025-12-27T10:00:05.123456+00:00",
     "duration_seconds": 5.12
   }
   ```

4. **Run actual maintenance (makes changes):**
   ```bash
   curl -X POST "http://localhost:8000/api/v1/system/maintenance/run?cleanup_verifications=true&verification_days=30&cleanup_trends=true&trend_days=7&optimize_tables=true"
   ```

   **Expected Response:**
   ```json
   {
     "status": "success",
     "start_time": "2025-12-27T10:05:00.000000+00:00",
     "dry_run": false,
     "tasks": {
       "cleanup_verifications": {
         "status": "success",
         "verifications_deleted": 5,
         "verifications_found": 5,
         "cutoff_date": "2025-11-27T10:05:00.000000+00:00"
       },
       "cleanup_trends": {
         "status": "success",
         "trends_deleted": 3,
         "trends_found": 3,
         "cutoff_date": "2025-12-20T10:05:00.000000+00:00"
       },
       "optimize_tables": {
         "status": "success",
         "tables_optimized": 5,
         "tables": ["articles", "verifications", "verification_factors", "verification_sources", "trends"]
       }
     },
     "end_time": "2025-12-27T10:05:08.456789+00:00",
     "duration_seconds": 8.46
   }
   ```

### Method 3: Python Script Testing

You can also test individual functions programmatically:

```python
import asyncio
from app.tasks.database_maintenance import (
    archive_old_articles,
    cleanup_old_verifications,
    cleanup_old_trends,
    optimize_database_tables,
    run_maintenance,
    get_maintenance_stats
)

# Test dry-run mode
async def test_maintenance():
    # Dry run - no changes
    result = await run_maintenance(
        archive_articles=False,
        cleanup_verifications=True,
        verification_days=30,
        cleanup_trends=True,
        trend_days=7,
        optimize_tables=True,
        dry_run=True
    )
    print(f"Dry run result: {result}")
    
    # Actual maintenance
    result = await run_maintenance(
        archive_articles=False,
        cleanup_verifications=True,
        verification_days=30,
        cleanup_trends=True,
        trend_days=7,
        optimize_tables=True,
        dry_run=False
    )
    print(f"Maintenance result: {result}")
    
    # Get statistics
    stats = get_maintenance_stats()
    print(f"Maintenance stats: {stats}")

asyncio.run(test_maintenance())
```

## Scheduled Maintenance

The maintenance is automatically scheduled to run **daily at 2:00 AM** via APScheduler.

To verify the scheduler is running:
1. Check the application logs on startup - you should see:
   ```
   ✅ Database maintenance scheduled to run daily at 2:00 AM
   ```

2. Check scheduler status:
   ```bash
   curl http://localhost:8000/api/v1/system/scheduler/status
   ```

## Configuration Options

### Maintenance Parameters

- **`archive_articles`** (bool): Whether to archive old articles (default: False)
- **`archive_days`** (int): Archive articles older than N days (default: 90)
- **`cleanup_verifications`** (bool): Whether to clean up old verifications (default: True)
- **`verification_days`** (int): Delete verifications older than N days (default: 30)
- **`cleanup_trends`** (bool): Whether to clean up old trends (default: True)
- **`trend_days`** (int): Delete trends older than N days (default: 7)
- **`optimize_tables`** (bool): Whether to optimize database tables (default: True)
- **`dry_run`** (bool): If True, only report what would be done (default: False)

## Expected Behavior

### Archive Old Articles
- Finds articles older than specified days
- Excludes breaking news and trending articles
- Deletes old articles (archive table feature is optional)

### Cleanup Old Verifications
- Finds verification records older than specified days
- Deletes records and cascades to related factors and sources
- Handles enum conversion issues gracefully

### Cleanup Old Trends
- Finds trend records older than specified days
- Optionally preserves hot trends
- Deletes old trend records

### Optimize Tables
- Runs `OPTIMIZE TABLE` on specified tables
- Improves database performance
- Handles missing tables gracefully

## Error Handling

The maintenance system includes robust error handling:
- **Enum conversion errors**: Automatically falls back to raw SQL queries
- **Missing tables**: Logs warnings but continues with other tables
- **Concurrent execution**: Prevents multiple maintenance runs simultaneously
- **Transaction safety**: All operations are wrapped in database transactions

## Monitoring

### Check Maintenance Statistics

```bash
curl http://localhost:8000/api/v1/system/maintenance/status
```

### View Logs

Maintenance operations are logged with the `database_maintenance` logger. Check logs for:
- Start/completion of maintenance tasks
- Number of records processed
- Any errors or warnings
- Duration of operations

## Troubleshooting

### Issue: Enum conversion errors
**Solution**: The system automatically handles this by using raw SQL queries when enum conversion fails. This is expected behavior when database has legacy data with lowercase enum values.

### Issue: Maintenance not running
**Solution**: 
1. Check if scheduler is started: `GET /api/v1/system/scheduler/status`
2. Verify maintenance is scheduled: Check logs for "Database maintenance scheduled"
3. Manually trigger: `POST /api/v1/system/maintenance/run`

### Issue: Tables not optimizing
**Solution**: Some tables may not exist or may be locked. Check logs for specific error messages. The system continues with other tables even if some fail.

## Success Criteria

✅ All test cases pass  
✅ Maintenance runs successfully in dry-run mode  
✅ Maintenance runs successfully in actual mode  
✅ Statistics are tracked correctly  
✅ API endpoints respond correctly  
✅ Scheduled maintenance is configured  
✅ Error handling works for edge cases  

## Next Steps

After Phase 4.4 is complete, the next phase would be:
- **Phase 5: Frontend Integration** - Integrating the backend with the React frontend

---

**Phase 4.4 Status: ✅ COMPLETE**

All maintenance tasks are implemented, tested, and scheduled. The system is ready for production use.

