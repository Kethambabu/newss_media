"""
FastAPI Application Entry Point
Main application file that initializes FastAPI and sets up routes
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import Optional, List
from app.config import settings
from app.utils.logger import setup_logger

# Initialize logger
logger = setup_logger("news_media")

# Create FastAPI application with comprehensive API documentation
app = FastAPI(
    title="News & Media Intelligence Platform API",
    description="""
    ## Industrial-grade News & Media Intelligence Platform
    
    A comprehensive API for news aggregation, analysis, and verification powered by AutoGen multi-agent backend.
    
    ### Features
    
    - **News Feed**: Get paginated news articles with filtering and sorting
    - **Article Search**: Semantic search using Pinecone vector database
    - **Breaking News**: Real-time breaking news alerts with priority levels
    - **Verification**: Multi-agent fact-checking and credibility analysis
    - **Analytics**: Dashboard statistics, trends, sentiment analysis, and category distribution
    - **WebSocket**: Real-time updates via WebSocket connections
    
    ### Authentication
    
    Currently, the API does not require authentication. All endpoints are publicly accessible.
    
    ### Error Codes
    
    - **400 Bad Request**: Invalid request parameters or validation errors
    - **404 Not Found**: Resource not found (article, verification, etc.)
    - **500 Internal Server Error**: Server-side errors during processing
    - **501 Not Implemented**: Endpoint not yet implemented
    - **503 Service Unavailable**: Database or external service unavailable
    - **504 Gateway Timeout**: Request timeout (e.g., agent processing timeout)
    
    ### Rate Limiting
    
    Rate limiting is not currently implemented. Consider implementing for production use.
    
    ### Base URL
    
    All API endpoints are prefixed with `/api/v1/`
    
    ### WebSocket
    
    Real-time updates are available via WebSocket at `/ws/news/stream`
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    openapi_tags=[
        {
            "name": "news",
            "description": "News feed, articles, search, and breaking news endpoints"
        },
        {
            "name": "verification",
            "description": "News verification and fact-checking endpoints"
        },
        {
            "name": "analytics",
            "description": "Dashboard analytics, statistics, and trend analysis endpoints"
        },
        {
            "name": "websocket",
            "description": "Real-time WebSocket connections for live updates"
        }
    ],
    contact={
        "name": "API Support",
        "email": "support@newsmedia.com"
    },
    license_info={
        "name": "MIT",
        "url": "https://opensource.org/licenses/MIT"
    }
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Initialize application on startup"""
    logger.info("Starting News & Media Intelligence Platform API")
    logger.info(f"Environment: {settings.environment}")
    logger.info(f"Debug mode: {settings.debug}")
    logger.info(f"Server running on {settings.server_host}:{settings.server_port}")
    
    # Validate environment variables (only in development)
    if settings.is_development:
        try:
            from app.utils.env_validator import validate_environment
            if not validate_environment("phase_1.5"):
                logger.warning("Some environment variables may be missing. Run 'python validate_env.py' for details.")
        except Exception as e:
            logger.debug(f"Environment validation skipped: {e}")
    
    # Initialize services
    try:
        from app.services import pinecone_service, embedding_service, groq_client
        
        # Initialize Pinecone
        logger.info("Initializing Pinecone vector database...")
        if pinecone_service.initialize():
            logger.info("✅ Pinecone initialized successfully")
        else:
            logger.warning("⚠️ Pinecone initialization failed - some features may not work")
            logger.warning("Make sure PINECONE_API_KEY is set in .env file")
        
        # Initialize Groq
        logger.info("Initializing Groq client...")
        if groq_client.initialize():
            logger.info("✅ Groq initialized successfully")
        else:
            logger.warning("⚠️ Groq initialization failed - LLM features may not work")
            logger.warning("Make sure GROQ_API_KEY is set in .env file")
        
        # Initialize embedding service (requires Groq)
        embedding_service.initialize()
        
        # Initialize AutoGen coordinator and register agents
        try:
            from app.agents import (
                coordinator,
                news_fetcher_agent,
                credibility_analyzer_agent,
                sentiment_analyzer_agent,
                category_classifier_agent,
                breaking_news_detector_agent,
                trend_analyzer_agent,
                fact_checker_agent,
                source_verifier_agent
            )
            logger.info("Initializing AutoGen coordinator...")
            if coordinator.initialize():
                logger.info("✅ AutoGen coordinator initialized successfully")
                
                # Register all agents with coordinator
                logger.info("Registering agents with coordinator...")
                coordinator.register_agents({
                    "news_fetcher": news_fetcher_agent,
                    "credibility_analyzer": credibility_analyzer_agent,
                    "sentiment_analyzer": sentiment_analyzer_agent,
                    "category_classifier": category_classifier_agent,
                    "breaking_news_detector": breaking_news_detector_agent,
                    "trend_analyzer": trend_analyzer_agent,
                    "fact_checker": fact_checker_agent,
                    "source_verifier": source_verifier_agent
                })
                logger.info(f"✅ Registered {len(coordinator.get_registered_agents())} agents")
            else:
                logger.warning("⚠️ AutoGen coordinator initialization failed")
        except Exception as e:
            logger.warning(f"AutoGen coordinator initialization error: {e}")
        
        # Start background task scheduler (Phase 4.1)
        try:
            from app.tasks.scheduler import start_scheduler
            logger.info("Starting background task scheduler...")
            start_scheduler()
            logger.info("✅ Background task scheduler started successfully")
        except Exception as e:
            logger.warning(f"Failed to start scheduler: {e}")
            logger.warning("Scheduled news fetching will not be available")
        
    except Exception as e:
        logger.error(f"Error initializing services: {e}")
        logger.warning("Application will continue but some features may not work")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on application shutdown"""
    logger.info("Shutting down News & Media Intelligence Platform API")
    
    # Stop background task scheduler
    try:
        from app.tasks.scheduler import stop_scheduler
        stop_scheduler()
    except Exception as e:
        logger.error(f"Error stopping scheduler: {e}")
    
    # Close service connections
    try:
        from app.services import pinecone_service, groq_client
        from app.agents import coordinator
        pinecone_service.close()
        groq_client.close()
        coordinator.shutdown()
    except Exception as e:
        logger.error(f"Error closing service connections: {e}")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "News & Media Intelligence Platform API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "environment": settings.environment
    }


@app.get("/api/v1/system/scheduler/status")
async def get_scheduler_status():
    """
    Get scheduler status and statistics
    
    Returns scheduler information including:
    - Running status
    - Last fetch time
    - Fetch statistics
    - Scheduled jobs
    """
    try:
        from app.tasks.scheduler import get_scheduler_stats
        return get_scheduler_stats()
    except Exception as e:
        logger.error(f"Error getting scheduler status: {e}")
        return {
            "error": str(e),
            "status": "error"
        }


@app.post("/api/v1/system/scheduler/trigger-fetch")
async def trigger_manual_fetch(
    categories: Optional[List[str]] = None,
    max_articles: int = 20
):
    """
    Manually trigger a news fetch (for testing)
    
    This endpoint can take several minutes to complete as it:
    1. Fetches articles from NewsAPI
    2. Processes them through AI agents (sentiment, credibility, etc.)
    3. Stores them in the database
    
    Args:
        categories: Optional list of categories to fetch
        max_articles: Maximum articles per category
    
    Returns:
        Fetch result with status and statistics
    """
    try:
        from app.tasks.scheduler import fetch_and_process_news
        logger.info(f"Manual fetch triggered: categories={categories}, max_articles={max_articles}")
        
        # Run the fetch asynchronously - this can take 2-10 minutes depending on article count
        result = await fetch_and_process_news(
            categories=categories,
            max_articles_per_category=max_articles
        )
        
        logger.info(f"Manual fetch completed: {result.get('status', 'unknown')}")
        return result
    except Exception as e:
        logger.error(f"Error triggering manual fetch: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to fetch news: {str(e)}")


@app.post("/api/v1/system/trends/trigger-update")
async def trigger_manual_trend_update(
    time_window_hours: int = 24,
    max_topics: int = 20
):
    """
    Manually trigger a trend update (Phase 4.3)
    
    Args:
        time_window_hours: Number of hours to look back for articles (default: 24)
        max_topics: Maximum number of trending topics to identify (default: 20)
    
    Returns:
        Trend update result
    """
    try:
        from app.tasks.scheduler import update_trends
        result = await update_trends(
            time_window_hours=time_window_hours,
            max_topics=max_topics
        )
        return result
    except Exception as e:
        logger.error(f"Error triggering manual trend update: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/system/maintenance/run")
async def trigger_manual_maintenance(
    archive_articles: bool = False,
    archive_days: int = 90,
    cleanup_verifications: bool = True,
    verification_days: int = 30,
    cleanup_trends: bool = True,
    trend_days: int = 7,
    optimize_tables: bool = True,
    dry_run: bool = False
):
    """
    Manually trigger database maintenance (Phase 4.4)
    
    Args:
        archive_articles: Whether to archive old articles
        archive_days: Days threshold for article archiving
        cleanup_verifications: Whether to clean up old verifications
        verification_days: Days threshold for verification cleanup
        cleanup_trends: Whether to clean up old trends
        trend_days: Days threshold for trend cleanup
        optimize_tables: Whether to optimize database tables
        dry_run: If True, only report what would be done without actually doing it
    
    Returns:
        Maintenance result
    """
    try:
        from app.tasks.database_maintenance import run_maintenance
        result = await run_maintenance(
            archive_articles=archive_articles,
            archive_days=archive_days,
            cleanup_verifications=cleanup_verifications,
            verification_days=verification_days,
            cleanup_trends=cleanup_trends,
            trend_days=trend_days,
            optimize_tables=optimize_tables,
            dry_run=dry_run
        )
        return result
    except Exception as e:
        logger.error(f"Error triggering manual maintenance: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/system/maintenance/status")
async def get_maintenance_status():
    """
    Get database maintenance status and statistics (Phase 4.4)
    
    Returns:
        Maintenance status and statistics
    """
    try:
        from app.tasks.database_maintenance import get_maintenance_stats
        return get_maintenance_stats()
    except Exception as e:
        logger.error(f"Error getting maintenance status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/system/processing/status/{article_id}")
async def get_processing_status(article_id: str):
    """
    Get the processing status for a specific article (Phase 4.2).
    """
    try:
        from app.tasks.article_processor import article_processor
        status = article_processor.get_processing_status(article_id)
        if not status:
            raise HTTPException(status_code=404, detail=f"Processing status not found for article: {article_id}")
        return status
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting processing status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/system/processing/status")
async def get_all_processing_statuses():
    """
    Get processing statuses for all articles currently being processed or recently processed (Phase 4.2).
    """
    try:
        from app.tasks.article_processor import article_processor
        return {
            "statuses": article_processor.get_all_statuses(),
            "total": len(article_processor.processing_statuses)
        }
    except Exception as e:
        logger.error(f"Error getting all processing statuses: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/system/processing/process")
async def process_single_article(article: dict):
    """
    Process a single article through the complete pipeline (Phase 4.2).
    """
    try:
        from app.tasks.article_processor import article_processor
        result = await article_processor.process_article(article=article)
        return result
    except Exception as e:
        logger.error(f"Error processing article: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to process article: {str(e)}")


@app.post("/api/v1/system/processing/process-batch")
async def process_batch_articles(articles: List[dict], max_concurrent: int = 5):
    """
    Process multiple articles in batch with concurrency control (Phase 4.2).
    """
    try:
        from app.tasks.article_processor import article_processor
        result = await article_processor.process_batch(
            articles=articles,
            max_concurrent=max_concurrent
        )
        return result
    except Exception as e:
        logger.error(f"Error processing batch: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to process batch: {str(e)}")


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": str(exc) if settings.debug else "An error occurred"
        }
    )


# Import and include routers
try:
    from app.api.routes import news, verification, analytics, websocket, processing
    
    # Register news routes FIRST (before verification) to ensure proper route matching
    # News routes must be registered before verification routes to avoid conflicts
    app.include_router(news.router, prefix="/api/v1/news", tags=["news"])
    app.include_router(processing.router, prefix="/api/v1/processing", tags=["processing"])
    
    # Verify routes are registered
    feed_route = None
    for route in app.routes:
        if hasattr(route, 'path') and route.path == "/api/v1/news/feed":
            feed_route = route
            break
    
    if feed_route:
        logger.info(f"✅ Successfully registered /api/v1/news/feed route")
        logger.info(f"✅ Registered news router with {len(news.router.routes)} routes: {[r.path for r in news.router.routes if hasattr(r, 'path')]}")
    else:
        logger.error("❌ CRITICAL: /api/v1/news/feed route NOT found after registration!")
        raise RuntimeError("News feed route failed to register")
    
    app.include_router(verification.router, prefix="/api/v1/news", tags=["verification"])
    
    # Verify verification routes are registered
    verify_route = None
    for route in app.routes:
        if hasattr(route, 'path') and route.path == "/api/v1/news/verify":
            verify_route = route
            break
    
    if verify_route:
        logger.info(f"✅ Successfully registered /api/v1/news/verify route")
        logger.info(f"✅ Registered verification router with {len(verification.router.routes)} routes: {[r.path for r in verification.router.routes if hasattr(r, 'path')]}")
    else:
        logger.error("❌ CRITICAL: /api/v1/news/verify route NOT found after registration!")
    
    app.include_router(analytics.router, prefix="/api/v1/analytics", tags=["analytics"])
    app.include_router(websocket.router, prefix="/ws", tags=["websocket"])
    
    logger.info("✅ All routers registered successfully")
except Exception as e:
    logger.error(f"❌ CRITICAL ERROR registering routes: {e}", exc_info=True)
    raise


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.server_host,
        port=settings.server_port,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )

