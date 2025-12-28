"""
Background Task Scheduler
Handles scheduled tasks for news fetching and trend updates

Phase 4.1: News Fetching Scheduler Implementation
"""

import asyncio
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta, timezone
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from app.config import settings
from app.utils.logger import get_logger

logger = get_logger("scheduler")

# Create scheduler instance
scheduler = AsyncIOScheduler()

# Scheduler state
_fetching_in_progress = False
_last_fetch_time: Optional[datetime] = None
_fetch_stats = {
    "total_fetches": 0,
    "successful_fetches": 0,
    "failed_fetches": 0,
    "articles_fetched": 0,
    "articles_processed": 0,
    "duplicates_skipped": 0,
    "errors": []
}

# Trend update state
_trend_update_in_progress = False
_last_trend_update_time: Optional[datetime] = None
_trend_update_stats = {
    "total_updates": 0,
    "successful_updates": 0,
    "failed_updates": 0,
    "topics_identified": 0,
    "hot_topics": 0,
    "errors": []
}


async def fetch_and_process_news(
    categories: Optional[List[str]] = None,
    max_articles_per_category: int = 50,
    retry_count: int = 3
) -> Dict[str, Any]:
    """
    Fetch news articles and process them through the pipeline
    
    Args:
        categories: List of categories to fetch (None = all categories)
        max_articles_per_category: Maximum articles per category
        retry_count: Number of retry attempts on failure
    
    Returns:
        Dictionary with fetch statistics
    """
    global _fetching_in_progress, _last_fetch_time
    
    # Prevent concurrent fetches
    if _fetching_in_progress:
        logger.warning("News fetching already in progress, skipping this run")
        return {"status": "skipped", "reason": "already_in_progress"}
    
    _fetching_in_progress = True
    _last_fetch_time = datetime.now(timezone.utc)
    _fetch_stats["total_fetches"] += 1
    
    start_time = datetime.now(timezone.utc)
    logger.info("=" * 80)
    logger.info("Starting scheduled news fetch")
    logger.info(f"Categories: {categories or 'All'}")
    logger.info(f"Max articles per category: {max_articles_per_category}")
    logger.info("=" * 80)
    
    try:
        # Import agents and services
        from app.agents import news_fetcher_agent, coordinator
        from app.database.connection import get_db
        from app.database.models import Article as ArticleModel
        from app.services.embedding_service import embedding_service
        from app.services.pinecone_service import pinecone_service
        
        # Ensure agents are initialized
        if not news_fetcher_agent._initialized:
            logger.warning("News Fetcher Agent not initialized, initializing now...")
            if not news_fetcher_agent.initialize():
                raise Exception("Failed to initialize News Fetcher Agent")
        
        # Default categories if none specified
        if categories is None:
            categories = [
                "technology", "business", "health", "science", 
                "sports", "entertainment", "general"
            ]
        
        all_articles: List[Dict[str, Any]] = []
        fetch_errors: List[str] = []
        
        # Fetch from each category
        for category in categories:
            logger.info(f"Fetching articles for category: {category}")
            
            for attempt in range(retry_count):
                try:
                    # Fetch articles using News Fetcher Agent
                    articles = news_fetcher_agent.fetch_articles(
                        category=category,
                        limit=max_articles_per_category,
                        use_fallback=True
                    )
                    
                    if articles:
                        logger.info(f"✅ Fetched {len(articles)} articles for {category}")
                        all_articles.extend(articles)
                        break  # Success, move to next category
                    else:
                        logger.warning(f"No articles fetched for {category} (attempt {attempt + 1}/{retry_count})")
                        if attempt < retry_count - 1:
                            await asyncio.sleep(2 ** attempt)  # Exponential backoff
                        
                except Exception as e:
                    error_msg = f"Error fetching {category}: {str(e)}"
                    logger.error(error_msg)
                    fetch_errors.append(error_msg)
                    
                    if attempt < retry_count - 1:
                        wait_time = 2 ** attempt
                        logger.info(f"Retrying in {wait_time} seconds...")
                        await asyncio.sleep(wait_time)
                    else:
                        logger.error(f"Failed to fetch {category} after {retry_count} attempts")
        
        if not all_articles:
            logger.warning("No articles fetched from any category")
            _fetch_stats["failed_fetches"] += 1
            _fetch_stats["errors"].extend(fetch_errors)
            return {
                "status": "failed",
                "reason": "no_articles_fetched",
                "errors": fetch_errors
            }
        
        logger.info(f"Total articles fetched: {len(all_articles)}")
        _fetch_stats["articles_fetched"] += len(all_articles)
        
        # Process articles using the new article processing pipeline (Phase 4.2)
        from app.tasks.article_processor import article_processor
        
        processed_count = 0
        duplicate_count = 0
        error_count = 0
        
        # Process articles in batch with concurrency control
        batch_results = await article_processor.process_batch(
            articles=all_articles,
            max_concurrent=5,  # Process 5 articles concurrently
            progress_callback=None  # Can add progress callback if needed
        )
        
        # Update statistics
        processed_count = batch_results.get("successful", 0)
        duplicate_count = batch_results.get("duplicates", 0)
        error_count = batch_results.get("failed", 0)
        
        _fetch_stats["articles_processed"] += processed_count
        _fetch_stats["duplicates_skipped"] += duplicate_count
        
        # Log individual failures
        for failed_article in batch_results.get("failed_articles", []):
            error_msg = failed_article.get("error", "Unknown error")
            _fetch_stats["errors"].append(f"Article processing error: {error_msg}")
        
        # Log summary
        duration = (datetime.utcnow() - start_time).total_seconds()
        logger.info("=" * 80)
        logger.info("News fetch completed")
        logger.info(f"Duration: {duration:.2f} seconds")
        logger.info(f"Articles fetched: {len(all_articles)}")
        logger.info(f"Articles processed: {processed_count}")
        logger.info(f"Duplicates skipped: {duplicate_count}")
        logger.info(f"Errors: {error_count}")
        logger.info("=" * 80)
        
        _fetch_stats["successful_fetches"] += 1
        
        return {
            "status": "success",
            "articles_fetched": len(all_articles),
            "articles_processed": processed_count,
            "duplicates_skipped": duplicate_count,
            "errors": error_count,
            "duration_seconds": duration,
            "fetch_errors": fetch_errors
        }
        
    except Exception as e:
        logger.error(f"Critical error in news fetching: {e}", exc_info=True)
        _fetch_stats["failed_fetches"] += 1
        _fetch_stats["errors"].append(f"Critical error: {str(e)}")
        return {
            "status": "error",
            "error": str(e)
        }
    finally:
        _fetching_in_progress = False


def _update_article_with_analysis(article_id: str, analysis_result: Dict[str, Any]):
    """
    Update article in database with analysis results from coordinator
    
    Args:
        article_id: Article ID
        analysis_result: Analysis results from coordinator
    """
    try:
        from app.database.connection import get_db
        from app.database.models import Article as ArticleModel, SentimentEnum, BreakingNewsPriorityEnum
        import json
        
        with get_db() as db:
            article = db.query(ArticleModel).filter(ArticleModel.id == article_id).first()
            if not article:
                logger.warning(f"Article {article_id} not found for update")
                return
            
            # Update credibility score
            credibility_result = analysis_result.get("credibility")
            if credibility_result and isinstance(credibility_result, dict):
                score = credibility_result.get("score")
                if score is not None:
                    article.credibility_score = int(score)
            
            # Update sentiment
            sentiment_result = analysis_result.get("sentiment")
            if sentiment_result:
                if isinstance(sentiment_result, dict):
                    sentiment_str = sentiment_result.get("sentiment", "neutral")
                else:
                    sentiment_str = str(sentiment_result).lower()
                
                if sentiment_str in ["positive", "neutral", "negative"]:
                    article.sentiment = SentimentEnum(sentiment_str)
            
            # Update category
            category_result = analysis_result.get("category")
            if category_result:
                if isinstance(category_result, dict):
                    category_str = category_result.get("category") or category_result.get("primary_category")
                else:
                    category_str = str(category_result)
                
                if category_str:
                    article.category = category_str
            
            # Update breaking news status
            breaking_result = analysis_result.get("breaking_news")
            if breaking_result:
                if isinstance(breaking_result, dict):
                    is_breaking = breaking_result.get("is_breaking", False)
                    priority = breaking_result.get("priority")
                else:
                    is_breaking = bool(breaking_result)
                    priority = None
                
                article.is_breaking = is_breaking
                if priority and priority in ["critical", "high", "medium"]:
                    article.breaking_news_priority = BreakingNewsPriorityEnum(priority)
            
            # Update trending status
            trend_result = analysis_result.get("trends")
            if trend_result:
                if isinstance(trend_result, dict):
                    is_trending = trend_result.get("is_trending", False)
                else:
                    is_trending = bool(trend_result)
                article.is_trending = is_trending
            
            db.commit()
            logger.debug(f"Updated article {article_id} with analysis results")
            
    except Exception as e:
        logger.error(f"Error updating article {article_id} with analysis: {e}")


def schedule_news_fetching():
    """
    Schedule periodic news fetching
    Fetches news every 7 minutes (between 5-10 minutes as specified)
    """
    # Schedule to run every 7 minutes
    interval_minutes = 7
    
    scheduler.add_job(
        func=fetch_and_process_news,
        trigger=IntervalTrigger(minutes=interval_minutes),
        id="news_fetching",
        name="Scheduled News Fetching",
        replace_existing=True,
        max_instances=1,  # Only one instance at a time
        misfire_grace_time=300  # 5 minutes grace time
    )
    
    logger.info(f"✅ News fetching scheduled to run every {interval_minutes} minutes")


async def update_trends(
    time_window_hours: int = 24,
    max_topics: int = 20,
    retry_count: int = 3
) -> Dict[str, Any]:
    """
    Update trending topics by analyzing recent articles
    
    Args:
        time_window_hours: Number of hours to look back for articles (default: 24)
        max_topics: Maximum number of trending topics to identify (default: 20)
        retry_count: Number of retry attempts on failure
    
    Returns:
        Dictionary with trend update statistics
    """
    global _trend_update_in_progress, _last_trend_update_time, _trend_update_stats
    
    # Prevent concurrent updates
    if _trend_update_in_progress:
        logger.warning("Trend update already in progress, skipping this run")
        return {"status": "skipped", "reason": "already_in_progress"}
    
    _trend_update_in_progress = True
    _last_trend_update_time = datetime.now(timezone.utc)
    _trend_update_stats["total_updates"] += 1
    
    start_time = datetime.now(timezone.utc)
    logger.info("=" * 80)
    logger.info("Starting scheduled trend update")
    logger.info(f"Time window: Last {time_window_hours} hours")
    logger.info(f"Max topics: {max_topics}")
    logger.info("=" * 80)
    
    try:
        # Import required modules
        from app.agents import trend_analyzer_agent
        from app.database.connection import get_db
        from app.database.models import Article as ArticleModel
        from app.services.websocket_manager import broadcast_trends_update
        
        # Ensure agent is initialized
        if not trend_analyzer_agent._initialized:
            logger.warning("Trend Analyzer Agent not initialized, initializing now...")
            if not trend_analyzer_agent.initialize():
                raise Exception("Failed to initialize Trend Analyzer Agent")
        
        # Calculate time threshold
        time_threshold = datetime.now(timezone.utc) - timedelta(hours=time_window_hours)
        
        # Fetch articles from the last 24 hours
        logger.info(f"Fetching articles published after {time_threshold.isoformat()}")
        articles: List[Dict[str, Any]] = []
        
        with get_db() as db:
            db_articles = db.query(ArticleModel).filter(
                ArticleModel.published_at >= time_threshold
            ).order_by(ArticleModel.published_at.desc()).all()
            
            for article in db_articles:
                articles.append({
                    "id": article.id,
                    "title": article.title,
                    "content": article.content or article.summary or "",
                    "summary": article.summary,
                    "category": article.category,
                    "source": article.source,
                    "published_at": article.published_at,
                    "sentiment": article.sentiment.value if article.sentiment else "neutral",
                    "credibility_score": article.credibility_score
                })
        
        logger.info(f"Found {len(articles)} articles in the last {time_window_hours} hours")
        
        if len(articles) == 0:
            logger.warning("No articles found for trend analysis")
            _trend_update_stats["failed_updates"] += 1
            _trend_update_stats["errors"].append("No articles found in time window")
            return {
                "status": "failed",
                "reason": "no_articles",
                "articles_analyzed": 0,
                "topics_identified": 0
            }
        
        # Analyze trends using Trend Analyzer Agent
        trends = None
        last_error = None
        
        for attempt in range(retry_count):
            try:
                logger.info(f"Analyzing trends (attempt {attempt + 1}/{retry_count})...")
                trends = trend_analyzer_agent.analyze_trends(
                    articles=articles,
                    time_window_hours=time_window_hours,
                    max_topics=max_topics
                )
                break
            except Exception as e:
                last_error = e
                if attempt < retry_count - 1:
                    wait_time = 5 * (2 ** attempt)  # Exponential backoff
                    logger.warning(f"Trend analysis failed (attempt {attempt + 1}/{retry_count}), retrying in {wait_time}s: {e}")
                    await asyncio.sleep(wait_time)
                else:
                    logger.error(f"Trend analysis failed after {retry_count} attempts: {e}")
                    raise
        
        if not trends:
            logger.warning("No trends identified")
            _trend_update_stats["failed_updates"] += 1
            _trend_update_stats["errors"].append("No trends identified")
            return {
                "status": "failed",
                "reason": "no_trends",
                "articles_analyzed": len(articles),
                "topics_identified": 0
            }
        
        # Count hot topics
        hot_topics = [t for t in trends if t.get("is_hot", False)]
        hot_topics_count = len(hot_topics)
        
        # Update statistics
        _trend_update_stats["successful_updates"] += 1
        _trend_update_stats["topics_identified"] += len(trends)
        _trend_update_stats["hot_topics"] += hot_topics_count
        
        # Prepare trends data for WebSocket broadcast
        trends_data = {
            "trends": trends[:10],  # Top 10 trends
            "total_trends": len(trends),
            "hot_topics": hot_topics_count,
            "articles_analyzed": len(articles),
            "time_window_hours": time_window_hours,
            "updated_at": datetime.now(timezone.utc).isoformat()
        }
        
        # Broadcast trends update via WebSocket
        try:
            await broadcast_trends_update(trends_data)
            logger.info(f"✅ Trends broadcasted to WebSocket clients")
        except Exception as e:
            logger.warning(f"Failed to broadcast trends update: {e}")
            # Don't fail the whole operation if WebSocket broadcast fails
        
        end_time = datetime.now(timezone.utc)
        duration = (end_time - start_time).total_seconds()
        
        logger.info("=" * 80)
        logger.info("✅ Trend update completed successfully")
        logger.info(f"Articles analyzed: {len(articles)}")
        logger.info(f"Topics identified: {len(trends)}")
        logger.info(f"Hot topics: {hot_topics_count}")
        logger.info(f"Duration: {duration:.2f} seconds")
        logger.info("=" * 80)
        
        return {
            "status": "success",
            "articles_analyzed": len(articles),
            "topics_identified": len(trends),
            "hot_topics": hot_topics_count,
            "trends": trends[:10],  # Return top 10
            "duration_seconds": duration
        }
        
    except Exception as e:
        logger.error(f"❌ Trend update failed: {e}", exc_info=True)
        _trend_update_stats["failed_updates"] += 1
        _trend_update_stats["errors"].append(str(e))
        return {
            "status": "failed",
            "error": str(e),
            "articles_analyzed": 0,
            "topics_identified": 0
        }
    
    finally:
        _trend_update_in_progress = False


def schedule_database_maintenance():
    """
    Schedule periodic database maintenance
    Runs maintenance daily at 2 AM
    """
    from app.tasks.database_maintenance import run_maintenance
    from apscheduler.triggers.cron import CronTrigger
    
    scheduler.add_job(
        func=run_maintenance,
        trigger=CronTrigger(hour=2, minute=0),  # Run daily at 2 AM
        id="database_maintenance",
        name="Scheduled Database Maintenance",
        replace_existing=True,
        max_instances=1,  # Only one instance at a time
        misfire_grace_time=3600  # 1 hour grace time
    )
    
    logger.info("✅ Database maintenance scheduled to run daily at 2:00 AM")


def schedule_trend_updates():
    """
    Schedule periodic trend updates
    Updates trends every 20 minutes (between 15-30 minutes as specified)
    """
    # Schedule to run every 20 minutes
    interval_minutes = 20
    
    scheduler.add_job(
        func=update_trends,
        trigger=IntervalTrigger(minutes=interval_minutes),
        id="trend_updates",
        name="Scheduled Trend Updates",
        replace_existing=True,
        max_instances=1,  # Only one instance at a time
        misfire_grace_time=600  # 10 minutes grace time
    )
    
    logger.info(f"✅ Trend updates scheduled to run every {interval_minutes} minutes")


async def process_unprocessed_articles_background(limit: int = 50):
    """
    Background task to process unprocessed articles
    Finds articles without credibility scores or sentiment and processes them
    """
    try:
        from app.tasks.article_processor import article_processor
        from app.database.connection import get_db
        from app.database.models import Article as ArticleModel
        from sqlalchemy import or_
        
        logger.info(f"Processing unprocessed articles (limit: {limit})")
        
        with get_db() as db:
            # Find unprocessed articles
            unprocessed = db.query(ArticleModel).filter(
                or_(
                    ArticleModel.credibility_score.is_(None),
                    ArticleModel.credibility_score == 0,
                    ArticleModel.sentiment.is_(None)
                )
            ).limit(limit).all()
            
            if not unprocessed:
                logger.info("No unprocessed articles found")
                return {"status": "success", "processed": 0}
            
            logger.info(f"Found {len(unprocessed)} unprocessed articles")
            
            # Convert to article dictionaries
            articles_to_process = []
            for db_article in unprocessed:
                article_dict = {
                    "id": db_article.id,
                    "title": db_article.title,
                    "source": db_article.source,
                    "category": db_article.category,
                    "content": db_article.content,
                    "summary": db_article.summary or "",
                    "image_url": db_article.image_url,
                    "article_url": db_article.article_url,
                    "published_at": db_article.published_at,
                    "author": db_article.author
                }
                articles_to_process.append(article_dict)
            
            # Process articles
            results = await article_processor.process_batch(
                articles=articles_to_process,
                max_concurrent=5
            )
            
            logger.info(
                f"Processed unprocessed articles: "
                f"{results.get('successful', 0)} successful, "
                f"{results.get('failed', 0)} failed"
            )
            
            return {
                "status": "success",
                "processed": results.get("successful", 0),
                "failed": results.get("failed", 0),
                "total": len(articles_to_process)
            }
            
    except Exception as e:
        logger.error(f"Error processing unprocessed articles: {e}", exc_info=True)
        return {"status": "error", "error": str(e)}


def schedule_unprocessed_processing():
    """
    Schedule periodic processing of unprocessed articles
    Processes unprocessed articles every 10 minutes
    """
    interval_minutes = 10
    
    scheduler.add_job(
        func=process_unprocessed_articles_background,
        trigger=IntervalTrigger(minutes=interval_minutes),
        id="process_unprocessed",
        name="Process Unprocessed Articles",
        replace_existing=True,
        max_instances=1,
        misfire_grace_time=300  # 5 minutes grace time
    )
    
    logger.info(f"✅ Unprocessed article processing scheduled to run every {interval_minutes} minutes")


def start_scheduler():
    """Start the background task scheduler"""
    if not scheduler.running:
        scheduler.start()
        logger.info("✅ Background task scheduler started")
        
        # Schedule tasks
        schedule_news_fetching()
        schedule_trend_updates()
        schedule_database_maintenance()
        schedule_unprocessed_processing()
        
        logger.info("All scheduled tasks registered")
    else:
        logger.warning("Scheduler is already running")


def stop_scheduler():
    """Stop the background task scheduler"""
    if scheduler.running:
        scheduler.shutdown(wait=True)
        logger.info("Background task scheduler stopped")
    else:
        logger.warning("Scheduler is not running")


def get_scheduler_stats() -> Dict[str, Any]:
    """
    Get scheduler statistics
    
    Returns:
        Dictionary with scheduler statistics
    """
    return {
        "is_running": scheduler.running,
        "last_fetch_time": _last_fetch_time.isoformat() if _last_fetch_time else None,
        "fetching_in_progress": _fetching_in_progress,
        "fetch_stats": _fetch_stats.copy(),
        "last_trend_update_time": _last_trend_update_time.isoformat() if _last_trend_update_time else None,
        "trend_update_in_progress": _trend_update_in_progress,
        "trend_update_stats": _trend_update_stats.copy(),
        "scheduled_jobs": [
            {
                "id": job.id,
                "name": job.name,
                "next_run_time": job.next_run_time.isoformat() if job.next_run_time else None
            }
            for job in scheduler.get_jobs()
        ]
    }

