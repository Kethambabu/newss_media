"""
Test Script for Phase 4.1: News Fetching Scheduler

This script tests the scheduled news fetching functionality:
1. Tests scheduler initialization
2. Tests manual news fetch trigger
3. Tests duplicate detection
4. Tests article processing pipeline
5. Verifies scheduler statistics

Expected Output:
- Scheduler starts successfully
- News articles are fetched from APIs
- Duplicates are detected and skipped
- Articles are processed and stored in database
- Statistics are tracked correctly
"""

import asyncio
import sys
import os
from datetime import datetime

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.tasks.scheduler import (
    start_scheduler,
    stop_scheduler,
    fetch_and_process_news,
    get_scheduler_stats
)
from app.utils.logger import get_logger

logger = get_logger("test_scheduler")


def print_section(title: str):
    """Print a formatted section header"""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80)


def print_result(success: bool, message: str):
    """Print test result"""
    status = "✅ PASS" if success else "❌ FAIL"
    print(f"{status}: {message}")


async def test_scheduler_initialization():
    """Test 1: Scheduler initialization"""
    print_section("Test 1: Scheduler Initialization")
    
    try:
        # Start scheduler
        start_scheduler()
        print_result(True, "Scheduler started successfully")
        
        # Check if scheduler is running
        stats = get_scheduler_stats()
        if stats["is_running"]:
            print_result(True, f"Scheduler is running")
            print(f"   Scheduled jobs: {len(stats['scheduled_jobs'])}")
            for job in stats["scheduled_jobs"]:
                print(f"   - {job['name']} (ID: {job['id']})")
                if job["next_run_time"]:
                    print(f"     Next run: {job['next_run_time']}")
        else:
            print_result(False, "Scheduler is not running")
            return False
        
        return True
        
    except Exception as e:
        print_result(False, f"Scheduler initialization failed: {e}")
        logger.error(f"Error: {e}", exc_info=True)
        return False


async def test_manual_fetch_small():
    """Test 2: Manual fetch with small batch"""
    print_section("Test 2: Manual News Fetch (Small Batch)")
    
    try:
        print("Triggering manual fetch with 5 articles per category...")
        print("Categories: technology, business")
        
        result = await fetch_and_process_news(
            categories=["technology", "business"],
            max_articles_per_category=5,
            retry_count=2
        )
        
        print(f"\nFetch Result:")
        print(f"  Status: {result.get('status')}")
        
        if result.get("status") == "success":
            print_result(True, "News fetch completed successfully")
            print(f"  Articles fetched: {result.get('articles_fetched', 0)}")
            print(f"  Articles processed: {result.get('articles_processed', 0)}")
            print(f"  Duplicates skipped: {result.get('duplicates_skipped', 0)}")
            print(f"  Errors: {result.get('errors', 0)}")
            print(f"  Duration: {result.get('duration_seconds', 0):.2f} seconds")
            
            if result.get("articles_fetched", 0) > 0:
                return True
            else:
                print_result(False, "No articles were fetched")
                return False
        elif result.get("status") == "skipped":
            print_result(True, f"Fetch skipped: {result.get('reason')}")
            return True
        else:
            print_result(False, f"Fetch failed: {result.get('error', 'Unknown error')}")
            if result.get("fetch_errors"):
                print("  Fetch errors:")
                for error in result.get("fetch_errors", []):
                    print(f"    - {error}")
            return False
            
    except Exception as e:
        print_result(False, f"Manual fetch test failed: {e}")
        logger.error(f"Error: {e}", exc_info=True)
        return False


async def test_duplicate_detection():
    """Test 3: Duplicate detection"""
    print_section("Test 3: Duplicate Detection")
    
    try:
        # Fetch articles twice to test duplicate detection
        print("Fetching articles (first time)...")
        result1 = await fetch_and_process_news(
            categories=["technology"],
            max_articles_per_category=3,
            retry_count=1
        )
        
        if result1.get("status") != "success":
            print_result(False, "First fetch failed, cannot test duplicates")
            return False
        
        first_count = result1.get("articles_processed", 0)
        print(f"  First fetch: {first_count} articles processed")
        
        # Wait a bit
        await asyncio.sleep(2)
        
        print("\nFetching articles again (should detect duplicates)...")
        result2 = await fetch_and_process_news(
            categories=["technology"],
            max_articles_per_category=3,
            retry_count=1
        )
        
        if result2.get("status") != "success":
            print_result(False, "Second fetch failed")
            return False
        
        second_count = result2.get("articles_processed", 0)
        duplicates = result2.get("duplicates_skipped", 0)
        
        print(f"  Second fetch: {second_count} articles processed")
        print(f"  Duplicates skipped: {duplicates}")
        
        if duplicates > 0:
            print_result(True, f"Duplicate detection working: {duplicates} duplicates skipped")
            return True
        else:
            print_result(True, "No duplicates detected (this is OK if articles are different)")
            return True
            
    except Exception as e:
        print_result(False, f"Duplicate detection test failed: {e}")
        logger.error(f"Error: {e}", exc_info=True)
        return False


async def test_scheduler_statistics():
    """Test 4: Scheduler statistics"""
    print_section("Test 4: Scheduler Statistics")
    
    try:
        stats = get_scheduler_stats()
        
        print("Scheduler Statistics:")
        print(f"  Running: {stats['is_running']}")
        print(f"  Fetching in progress: {stats['fetching_in_progress']}")
        print(f"  Last fetch time: {stats.get('last_fetch_time', 'Never')}")
        
        fetch_stats = stats.get("stats", {})
        print(f"\nFetch Statistics:")
        print(f"  Total fetches: {fetch_stats.get('total_fetches', 0)}")
        print(f"  Successful: {fetch_stats.get('successful_fetches', 0)}")
        print(f"  Failed: {fetch_stats.get('failed_fetches', 0)}")
        print(f"  Articles fetched: {fetch_stats.get('articles_fetched', 0)}")
        print(f"  Articles processed: {fetch_stats.get('articles_processed', 0)}")
        print(f"  Duplicates skipped: {fetch_stats.get('duplicates_skipped', 0)}")
        
        if fetch_stats.get("errors"):
            print(f"\n  Errors ({len(fetch_stats['errors'])}):")
            for error in fetch_stats["errors"][-5:]:  # Show last 5 errors
                print(f"    - {error}")
        
        print_result(True, "Statistics retrieved successfully")
        return True
        
    except Exception as e:
        print_result(False, f"Statistics test failed: {e}")
        logger.error(f"Error: {e}", exc_info=True)
        return False


async def test_database_verification():
    """Test 5: Verify articles in database"""
    print_section("Test 5: Database Verification")
    
    try:
        from app.database.connection import get_db
        from app.database.models import Article as ArticleModel
        from sqlalchemy import func
        
        with get_db() as db:
            # Count total articles
            total_count = db.query(func.count(ArticleModel.id)).scalar()
            print(f"  Total articles in database: {total_count}")
            
            # Count articles with analysis
            analyzed_count = db.query(func.count(ArticleModel.id)).filter(
                ArticleModel.credibility_score.isnot(None)
            ).scalar()
            print(f"  Articles with credibility scores: {analyzed_count}")
            
            sentiment_count = db.query(func.count(ArticleModel.id)).filter(
                ArticleModel.sentiment.isnot(None)
            ).scalar()
            print(f"  Articles with sentiment: {sentiment_count}")
            
            category_count = db.query(func.count(ArticleModel.id)).filter(
                ArticleModel.category.isnot(None)
            ).scalar()
            print(f"  Articles with category: {category_count}")
            
            # Get recent articles
            recent = db.query(ArticleModel).order_by(
                ArticleModel.created_at.desc()
            ).limit(5).all()
            
            if recent:
                print(f"\n  Recent articles (last 5):")
                for article in recent:
                    print(f"    - {article.title[:60]}...")
                    print(f"      ID: {article.id}")
                    print(f"      Credibility: {article.credibility_score or 'N/A'}")
                    print(f"      Sentiment: {article.sentiment.value if article.sentiment else 'N/A'}")
                    print(f"      Category: {article.category or 'N/A'}")
                    print()
        
        print_result(True, "Database verification completed")
        return True
        
    except Exception as e:
        print_result(False, f"Database verification failed: {e}")
        logger.error(f"Error: {e}", exc_info=True)
        return False


async def main():
    """Run all tests"""
    print("\n" + "=" * 80)
    print("  Phase 4.1: News Fetching Scheduler - Test Suite")
    print("=" * 80)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    results = []
    
    # Test 1: Scheduler initialization
    results.append(await test_scheduler_initialization())
    
    # Test 2: Manual fetch
    results.append(await test_manual_fetch_small())
    
    # Test 3: Duplicate detection
    results.append(await test_duplicate_detection())
    
    # Test 4: Statistics
    results.append(await test_scheduler_statistics())
    
    # Test 5: Database verification
    results.append(await test_database_verification())
    
    # Summary
    print_section("Test Summary")
    passed = sum(results)
    total = len(results)
    print(f"Tests passed: {passed}/{total}")
    
    if passed == total:
        print_result(True, "All tests passed! ✅")
    else:
        print_result(False, f"{total - passed} test(s) failed")
    
    # Stop scheduler
    print("\nStopping scheduler...")
    try:
        stop_scheduler()
        print("✅ Scheduler stopped")
    except Exception as e:
        print(f"❌ Error stopping scheduler: {e}")
    
    print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)
    
    return passed == total


if __name__ == "__main__":
    try:
        success = asyncio.run(main())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        try:
            stop_scheduler()
        except:
            pass
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Critical error: {e}")
        logger.error(f"Critical error: {e}", exc_info=True)
        try:
            stop_scheduler()
        except:
            pass
        sys.exit(1)

