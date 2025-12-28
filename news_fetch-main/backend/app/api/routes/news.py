"""
News API Routes
Endpoints for news feed, articles, and breaking news

Phase 3.2: News Feed Endpoints Implementation
"""

from fastapi import APIRouter, Query, HTTPException, Depends
from sqlalchemy.orm import Session, load_only, defer
from sqlalchemy import desc, asc, or_, text
from typing import Optional, List, Generator
from datetime import datetime, timedelta
from app.api.schemas import Article, BreakingNews
from app.database.connection import get_db_session
from app.database.models import Article as ArticleModel, SentimentEnum, BreakingNewsPriorityEnum
from app.services.pinecone_service import pinecone_service
from app.services.embedding_service import embedding_service
from app.utils.helpers import calculate_time_ago
from app.utils.logger import get_logger

logger = get_logger("news_api")

router = APIRouter()


def _determine_verdict_from_score(score: int) -> str:
    """
    Determine verdict based on credibility score
    Uses same logic as FactCheckerAgent
    
    Args:
        score: Credibility score (0-100)
        
    Returns:
        Verdict string: "credible", "suspicious", or "fake"
    """
    if score >= 70:
        return "credible"
    elif score >= 40:
        return "suspicious"
    else:
        return "fake"


def _convert_db_article_to_schema(db_article: ArticleModel) -> Article:
    """
    Convert database Article model to API Article schema
    
    Args:
        db_article: Database article model
        
    Returns:
        Article schema instance
    """
    # Calculate relative timestamp
    timestamp = calculate_time_ago(db_article.published_at or db_article.created_at)
    
    # Convert sentiment enum to string
    sentiment_str = "neutral"
    if db_article.sentiment:
        sentiment_str = db_article.sentiment.value
    
    # Calculate credibility score (default to 0 if None)
    credibility_score = db_article.credibility_score if db_article.credibility_score is not None else 0
    
    # Determine verdict from credibility score
    verdict = _determine_verdict_from_score(credibility_score)
    
    # Get breaking news priority
    breaking_priority = None
    if db_article.is_breaking:
        breaking_priority = _get_breaking_news_priority(db_article)
    
    return Article(
        id=db_article.id,
        title=db_article.title,
        source=db_article.source or "Unknown",
        category=db_article.category or "Other",
        summary=db_article.summary or "",
        image_url=db_article.image_url,
        article_url=db_article.article_url,
        timestamp=timestamp,
        credibility_score=credibility_score,
        sentiment=sentiment_str,
        verdict=verdict,
        breaking_news_priority=breaking_priority,
        is_breaking=db_article.is_breaking or False,
        is_trending=db_article.is_trending or False
    )


def _get_breaking_news_priority(article: ArticleModel) -> Optional[str]:
    """
    Safely get breaking news priority, handling missing column
    
    Args:
        article: Database article model
        
    Returns:
        Priority string or None
    """
    try:
        if hasattr(article, 'breaking_news_priority') and article.breaking_news_priority:
            return article.breaking_news_priority.value
    except (AttributeError, Exception):
        pass
    return None


@router.get(
    "/feed",
    response_model=List[Article],
    summary="Get News Feed",
    description="""
    Get paginated news feed with optional filtering and sorting.
    
    Returns a list of articles matching the frontend NewsCard interface.
    Supports filtering by category, sentiment, and credibility score.
    
    **Query Parameters:**
    - `category`: Filter by article category (e.g., "Technology", "Politics", "Business")
    - `limit`: Number of articles to return (1-100, default: 20)
    - `offset`: Pagination offset for retrieving next page (default: 0)
    - `sort`: Sort field - `published_at`, `created_at`, or `credibility_score` (default: published_at)
    - `credibility_min`: Minimum credibility score filter (0-100)
    - `sentiment`: Filter by sentiment - `positive`, `neutral`, or `negative`
    
    **Response:**
    Returns an array of Article objects with all metadata including:
    - Article details (title, source, summary, URLs)
    - Analysis results (credibility score, sentiment, category)
    - Timestamps and trending status
    
    **Example Request:**
    ```
    GET /api/v1/news/feed?category=Technology&limit=20&offset=0&sort=published_at
    ```
    
    **Example Response:**
    ```json
    [
      {
        "id": "123e4567-e89b-12d3-a456-426614174000",
        "title": "Major Technology Companies Report Record Q4 Earnings",
        "source": "Reuters",
        "category": "Technology",
        "summary": "Leading tech giants have announced better-than-expected quarterly results...",
        "image_url": "https://example.com/image.jpg",
        "article_url": "https://example.com/article",
        "timestamp": "2 min ago",
        "credibility_score": 94,
        "sentiment": "positive",
        "is_breaking": false,
        "is_trending": false
      }
    ]
    ```
    """,
    responses={
        200: {
            "description": "Successfully retrieved news feed",
            "content": {
                "application/json": {
                    "example": [
                        {
                            "id": "123e4567-e89b-12d3-a456-426614174000",
                            "title": "Major Technology Companies Report Record Q4 Earnings",
                            "source": "Reuters",
                            "category": "Technology",
                            "summary": "Leading tech giants have announced better-than-expected quarterly results...",
                            "image_url": "https://example.com/image.jpg",
                            "article_url": "https://example.com/article",
                            "timestamp": "2 min ago",
                            "credibility_score": 94,
                            "sentiment": "positive",
                            "is_breaking": False,
                            "is_trending": False
                        }
                    ]
                }
            }
        },
        400: {
            "description": "Bad Request - Invalid query parameters",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Invalid sentiment. Must be one of: positive, neutral, negative"
                    }
                }
            }
        },
        500: {
            "description": "Internal Server Error",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Failed to fetch news feed"
                    }
                }
            }
        },
        503: {
            "description": "Service Unavailable - Database connection error",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Database connection failed"
                    }
                }
            }
        }
    }
)
async def get_news_feed(
    category: Optional[str] = Query(None, description="Filter by category (e.g., Technology, Politics, Business)"),
    limit: int = Query(20, ge=1, le=100, description="Number of articles to return (1-100)"),
    offset: int = Query(0, ge=0, description="Pagination offset"),
    sort: str = Query("published_at", description="Sort field: published_at, created_at, or credibility_score"),
    credibility_min: Optional[int] = Query(None, ge=0, le=100, description="Minimum credibility score (0-100)"),
    sentiment: Optional[str] = Query(None, description="Filter by sentiment: positive, neutral, or negative"),
    db: Session = Depends(get_db_session)
):
    logger.info("get_news_feed function CALLED - This is the NEW implementation")
    logger.info(f"Feed params: category={category}, limit={limit}, offset={offset}, sort={sort}, credibility_min={credibility_min}, sentiment={sentiment}")
    try:
        # Start with base query
        # Defer breaking_news_priority to avoid loading it if it doesn't exist in DB
        query = db.query(ArticleModel).options(defer(ArticleModel.breaking_news_priority))
        
        # Apply filters
        if category:
            query = query.filter(ArticleModel.category == category)
        
        if credibility_min is not None:
            query = query.filter(ArticleModel.credibility_score >= credibility_min)
        
        if sentiment:
            # Validate sentiment value
            valid_sentiments = ["positive", "neutral", "negative"]
            if sentiment.lower() not in valid_sentiments:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid sentiment. Must be one of: {', '.join(valid_sentiments)}"
                )
            # Convert string to enum
            try:
                sentiment_enum = SentimentEnum(sentiment.lower())
                query = query.filter(ArticleModel.sentiment == sentiment_enum)
            except ValueError as ve:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid sentiment value: {sentiment}"
                )
        
        # Apply sorting
        valid_sort_fields = ["published_at", "created_at", "credibility_score"]
        if sort not in valid_sort_fields:
            logger.warning(f"Invalid sort field '{sort}', defaulting to 'published_at'")
            sort = "published_at"
        
        # Get sort column
        sort_column = getattr(ArticleModel, sort, ArticleModel.published_at)
        
        # Apply sorting (default to descending for dates, ascending for scores)
        if sort == "credibility_score":
            query = query.order_by(desc(sort_column))
        else:
            query = query.order_by(desc(sort_column))
        
        # Apply pagination
        query = query.offset(offset).limit(limit)
        
        # Execute query with error handling for missing columns
        try:
            db_articles = query.all()
        except Exception as query_error:
            error_str = str(query_error)
            # Check if error is due to missing breaking_news_priority column
            if "breaking_news_priority" in error_str and "Unknown column" in error_str:
                logger.warning("Database missing breaking_news_priority column, using raw SQL workaround")
                # Use raw SQL to select only existing columns
                try:
                    sql = """
                    SELECT id, title, source, category, summary, image_url, article_url,
                           published_at, created_at, credibility_score, sentiment,
                           is_breaking, is_trending
                    FROM articles
                    WHERE 1=1
                    """
                    params = {}
                    
                    if category:
                        sql += " AND category = :category"
                        params['category'] = category
                    if credibility_min is not None:
                        sql += " AND credibility_score >= :credibility_min"
                        params['credibility_min'] = credibility_min
                    if sentiment:
                        sql += " AND sentiment = :sentiment"
                        params['sentiment'] = sentiment.lower()
                    
                    # Add sorting
                    if sort == "credibility_score":
                        sql += " ORDER BY credibility_score DESC"
                    elif sort == "created_at":
                        sql += " ORDER BY created_at DESC"
                    else:
                        sql += " ORDER BY published_at DESC"
                    
                    sql += " LIMIT :limit OFFSET :offset"
                    params['limit'] = limit
                    params['offset'] = offset
                    
                    result = db.execute(text(sql), params)
                    rows = result.fetchall()
                    
                    # Convert rows to ArticleModel-like objects
                    db_articles = []
                    for row in rows:
                        # Create ArticleModel instance with row data
                        row_dict = dict(row._mapping)
                        # Create a minimal ArticleModel-like object
                        article = ArticleModel()
                        for key, value in row_dict.items():
                            setattr(article, key, value)
                        db_articles.append(article)
                except Exception as sql_error:
                    logger.error(f"Raw SQL query also failed: {sql_error}", exc_info=True)
                    raise HTTPException(
                        status_code=500,
                        detail="Database query failed. Please check database schema."
                    )
            else:
                logger.error(f"Database query error: {query_error}", exc_info=True)
                raise HTTPException(
                    status_code=500,
                    detail=f"Database query failed: {str(query_error)}"
                )
        
        # Convert to schema
        try:
            articles = [_convert_db_article_to_schema(article) for article in db_articles]
            logger.info(f"Converted {len(articles)} articles to schema format")
            if articles and len(articles) > 0:
                logger.debug(f"Sample article: id={articles[0].id}, title={articles[0].title[:50]}..., source={articles[0].source}, category={articles[0].category}")
        except Exception as convert_error:
            logger.error(f"Error converting articles to schema: {convert_error}", exc_info=True)
            raise HTTPException(
                status_code=500,
                detail="Error processing article data"
            )
        
        logger.info(f"Retrieved {len(articles)} articles (offset={offset}, limit={limit})")
        return articles
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching news feed: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch news feed: {str(e)}"
        )


@router.get(
    "/breaking/latest",
    response_model=List[BreakingNews],
    summary="Get Latest Breaking News (Last 1 Hour)",
    description="""
    Get breaking news articles published in the last hour.
    
    This endpoint is optimized for real-time updates and provides the most recent
    breaking news. Results are sorted by priority (critical > high > medium) and
    then by recency.
    
    **Query Parameters:**
    - `limit`: Number of items to return (1-50, default: 10)
    
    **Priority Levels:**
    - `critical`: Highest priority (e.g., major security breaches, natural disasters)
    - `high`: High priority (e.g., significant political events)
    - `medium`: Standard breaking news
    
    **Example Request:**
    ```
    GET /api/v1/news/breaking/latest?limit=10
    ```
    
    **Example Response:**
    ```json
    [
      {
        "id": 1,
        "title": "Major Cybersecurity Breach Affects Multiple Government Agencies",
        "priority": "critical",
        "time": "2 min ago",
        "source": "Reuters",
        "credibility": 94
      }
    ]
    ```
    """,
    responses={
        200: {
            "description": "Successfully retrieved latest breaking news",
            "content": {
                "application/json": {
                    "example": [
                        {
                            "id": 1,
                            "title": "Major Cybersecurity Breach Affects Multiple Government Agencies",
                            "priority": "critical",
                            "time": "2 min ago",
                            "source": "Reuters",
                            "credibility": 94
                        }
                    ]
                }
            }
        },
        500: {
            "description": "Internal Server Error",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Failed to fetch latest breaking news"
                    }
                }
            }
        }
    }
)
async def get_latest_breaking_news(
    limit: int = Query(10, ge=1, le=50, description="Number of latest breaking news items to return (1-50)"),
    db: Session = Depends(get_db_session)
):
    try:
        logger.info(f"Fetching latest breaking news (last 1 hour): limit={limit}")
        
        # Calculate time threshold (1 hour ago)
        one_hour_ago = datetime.utcnow() - timedelta(hours=1)
        
        # Query breaking news from last hour - defer breaking_news_priority
        query = db.query(ArticleModel).options(
            defer(ArticleModel.breaking_news_priority)
        ).filter(
            ArticleModel.is_breaking == True,
            ArticleModel.published_at >= one_hour_ago
        )
        
        # Sort by recency (most recent first)
        query = query.order_by(desc(ArticleModel.published_at)).limit(limit * 2)  # Get extra for priority sorting
        
        # Execute query
        db_articles = query.all()
        
        if not db_articles:
            logger.info("No breaking news found in the last hour")
            return []
        
        # Convert to BreakingNews schema with proper priority sorting
        breaking_news_list = []
        for article in db_articles:
            # Calculate relative time
            time_str = calculate_time_ago(article.published_at or article.created_at)
            
            # Get priority string (default to medium if column doesn't exist)
            priority_str = _get_breaking_news_priority(article) or "medium"
            
            breaking_news_list.append({
                "article": article,
                "priority": priority_str,
                "time_str": time_str,
                "published_at": article.published_at or article.created_at
            })
        
        # Sort by priority (critical > high > medium) then by recency
        priority_order = {"critical": 3, "high": 2, "medium": 1}
        breaking_news_list.sort(
            key=lambda x: (
                priority_order.get(x["priority"], 0),
                x["published_at"]
            ),
            reverse=True
        )
        
        # Convert to BreakingNews schema with sequential IDs
        result = []
        for idx, item in enumerate(breaking_news_list[:limit], start=1):
            result.append(BreakingNews(
                id=idx,  # Sequential ID for frontend
                title=item["article"].title,
                priority=item["priority"],
                time=item["time_str"],
                source=item["article"].source or "Unknown",
                credibility=item["article"].credibility_score or 0
            ))
        
        logger.info(f"Retrieved {len(result)} latest breaking news items (last 1 hour)")
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching latest breaking news: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to fetch latest breaking news")


@router.get(
    "/breaking",
    response_model=List[BreakingNews],
    summary="Get Breaking News",
    description="""
    Get breaking news articles with optional priority filtering.
    
    Returns prioritized breaking news articles sorted by priority (critical > high > medium)
    and then by recency. Supports filtering by priority level.
    
    **Query Parameters:**
    - `priority`: Filter by priority level - `critical`, `high`, or `medium` (optional)
    - `limit`: Number of items to return (1-50, default: 10)
    
    **Example Request:**
    ```
    GET /api/v1/news/breaking?priority=critical&limit=5
    ```
    
    **Example Response:**
    ```json
    [
      {
        "id": 1,
        "title": "Major Cybersecurity Breach Affects Multiple Government Agencies",
        "priority": "critical",
        "time": "2 min ago",
        "source": "Reuters",
        "credibility": 94
      }
    ]
    ```
    """,
    responses={
        200: {
            "description": "Successfully retrieved breaking news",
            "content": {
                "application/json": {
                    "example": [
                        {
                            "id": 1,
                            "title": "Major Cybersecurity Breach",
                            "priority": "critical",
                            "time": "2 min ago",
                            "source": "Reuters",
                            "credibility": 94
                        }
                    ]
                }
            }
        },
        400: {
            "description": "Bad Request - Invalid priority value",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Invalid priority. Must be one of: critical, high, medium"
                    }
                }
            }
        },
        500: {
            "description": "Internal Server Error",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Failed to fetch breaking news"
                    }
                }
            }
        }
    }
)
async def get_breaking_news(
    priority: Optional[str] = Query(None, description="Filter by priority: critical, high, or medium"),
    limit: int = Query(10, ge=1, le=50, description="Number of breaking news items to return (1-50)"),
    db: Session = Depends(get_db_session)
):
    try:
        logger.info(f"Fetching breaking news: priority={priority}, limit={limit}")
        
        # Start with base query for breaking news - defer breaking_news_priority
        query = db.query(ArticleModel).options(
            defer(ArticleModel.breaking_news_priority)
        ).filter(ArticleModel.is_breaking == True)
        
        # Apply priority filter (only if column exists)
        if priority:
            valid_priorities = ["critical", "high", "medium"]
            if priority.lower() not in valid_priorities:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid priority. Must be one of: {', '.join(valid_priorities)}"
                )
            # Try to filter by priority if column exists
            try:
                priority_enum = BreakingNewsPriorityEnum(priority.lower())
                if hasattr(ArticleModel, 'breaking_news_priority'):
                    query = query.filter(ArticleModel.breaking_news_priority == priority_enum)
            except (AttributeError, ValueError):
                # Column doesn't exist, skip priority filter
                logger.warning("breaking_news_priority column not found in database, skipping priority filter")
        
        # Sort by recency (most recent first)
        query = query.order_by(desc(ArticleModel.published_at)).limit(limit)
        
        # Execute query
        db_articles = query.all()
        
        # Convert to BreakingNews schema with proper priority sorting
        breaking_news_list = []
        for article in db_articles:
            # Calculate relative time
            time_str = calculate_time_ago(article.published_at or article.created_at)
            
            # Get priority string (default to medium if column doesn't exist)
            priority_str = _get_breaking_news_priority(article) or "medium"
            
            breaking_news_list.append({
                "article": article,
                "priority": priority_str,
                "time_str": time_str
            })
        
        # Sort by priority (critical > high > medium) then by recency
        priority_order = {"critical": 3, "high": 2, "medium": 1}
        breaking_news_list.sort(
            key=lambda x: (
                priority_order.get(x["priority"], 0),
                x["article"].published_at or x["article"].created_at
            ),
            reverse=True
        )
        
        # Convert to BreakingNews schema with sequential IDs
        result = []
        for idx, item in enumerate(breaking_news_list[:limit], start=1):
            result.append(BreakingNews(
                id=idx,  # Sequential ID for frontend
                title=item["article"].title,
                priority=item["priority"],
                time=item["time_str"],
                source=item["article"].source or "Unknown",
                credibility=item["article"].credibility_score or 0
            ))
        
        logger.info(f"Retrieved {len(result)} breaking news items")
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching breaking news: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to fetch breaking news")


@router.get(
    "/search",
    response_model=List[Article],
    summary="Search News Articles",
    description="""
    Semantic search for news articles using Pinecone vector database.
    
    Performs intelligent semantic search to find articles that are semantically similar
    to the query, not just keyword matches. Falls back to text-based search if Pinecone
    is unavailable.
    
    **Query Parameters:**
    - `q`: Search query text (required)
    - `limit`: Maximum number of results to return (1-100, default: 20)
    
    **Search Behavior:**
    1. First attempts semantic search using Pinecone vector similarity
    2. Searches in article title, summary, and content
    3. Falls back to text-based database search if Pinecone unavailable
    4. Results are sorted by relevance (Pinecone) or recency (text search)
    
    **Example Request:**
    ```
    GET /api/v1/news/search?q=artificial intelligence&limit=20
    ```
    
    **Example Response:**
    ```json
    [
      {
        "id": "123e4567-e89b-12d3-a456-426614174000",
        "title": "AI Regulation Framework Announced by Government",
        "source": "TechNews",
        "category": "Technology",
        "summary": "New regulations for artificial intelligence systems...",
        "credibility_score": 87,
        "sentiment": "neutral"
      }
    ]
    ```
    """,
    responses={
        200: {
            "description": "Successfully retrieved search results",
            "content": {
                "application/json": {
                    "example": [
                        {
                            "id": "123e4567-e89b-12d3-a456-426614174000",
                            "title": "AI Regulation Framework Announced",
                            "source": "TechNews",
                            "category": "Technology",
                            "summary": "New regulations for artificial intelligence systems...",
                            "credibility_score": 87,
                            "sentiment": "neutral"
                        }
                    ]
                }
            }
        },
        400: {
            "description": "Bad Request - Empty search query",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Search query cannot be empty"
                    }
                }
            }
        },
        500: {
            "description": "Internal Server Error",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Failed to search news"
                    }
                }
            }
        }
    }
)
async def search_news(
    q: str = Query(..., description="Search query text", example="artificial intelligence"),
    limit: int = Query(20, ge=1, le=100, description="Number of results to return (1-100)"),
    db: Session = Depends(get_db_session)
):
    try:
        if not q or not q.strip():
            raise HTTPException(status_code=400, detail="Search query cannot be empty")
        
        # Try semantic search with Pinecone first
        if pinecone_service._initialized and embedding_service._initialized:
            try:
                # Generate embedding for query
                query_embedding = embedding_service.generate_embedding(q)
                
                if query_embedding:
                    # Search Pinecone for similar articles
                    similar_articles = pinecone_service.search_similar_articles(
                        query_vector=query_embedding,
                        top_k=limit,
                        min_score=0.5,  # Minimum similarity score
                        namespace=pinecone_service.NAMESPACE_ARTICLES
                    )
                    
                    if similar_articles:
                        # Get article IDs from Pinecone results
                        article_ids = [article["id"] for article in similar_articles]
                        
                        # Fetch articles from database - defer breaking_news_priority
                        db_articles = db.query(ArticleModel).options(
                            defer(ArticleModel.breaking_news_priority)
                        ).filter(ArticleModel.id.in_(article_ids)).all()
                        
                        # Sort by Pinecone score (maintain order from Pinecone results)
                        article_dict = {article.id: article for article in db_articles}
                        sorted_articles = [
                            article_dict[article_id] 
                            for article_id in article_ids 
                            if article_id in article_dict
                        ]
                        
                        # Convert to schema
                        articles = [_convert_db_article_to_schema(article) for article in sorted_articles]
                        
                        logger.info(f"Semantic search found {len(articles)} articles for query: '{q[:50]}...'")
                        return articles
            except Exception as e:
                logger.warning(f"Pinecone search failed, falling back to text search: {e}")
        
        # Fallback: Text-based search in database
        logger.info(f"Using text-based search for query: '{q[:50]}...'")
        
        # Search in title, summary, and content
        search_filter = or_(
            ArticleModel.title.contains(q),
            ArticleModel.summary.contains(q),
            ArticleModel.content.contains(q)
        )
        
        # Text search - defer breaking_news_priority
        db_articles = db.query(ArticleModel).options(
            defer(ArticleModel.breaking_news_priority)
        ).filter(
            search_filter
        ).order_by(
            desc(ArticleModel.published_at)
        ).limit(limit).all()
        
        # Convert to schema
        articles = [_convert_db_article_to_schema(article) for article in db_articles]
        
        logger.info(f"Text search found {len(articles)} articles for query: '{q[:50]}...'")
        return articles
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error searching news: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to search news")


@router.get(
    "/{article_id}",
    response_model=Article,
    summary="Get Article by ID",
    description="""
    Get a single article by its unique identifier.
    
    Returns complete article details including all analysis results:
    - Full article content and metadata
    - Credibility analysis results
    - Sentiment analysis
    - Category classification
    - Breaking news status
    - Trending status
    
    **Path Parameters:**
    - `article_id`: Unique article identifier (UUID format)
    
    **Example Request:**
    ```
    GET /api/v1/news/123e4567-e89b-12d3-a456-426614174000
    ```
    
    **Example Response:**
    ```json
    {
      "id": "123e4567-e89b-12d3-a456-426614174000",
      "title": "Major Technology Companies Report Record Q4 Earnings",
      "source": "Reuters",
      "category": "Technology",
      "summary": "Leading tech giants have announced better-than-expected quarterly results...",
      "image_url": "https://example.com/image.jpg",
      "article_url": "https://example.com/article",
      "timestamp": "2 min ago",
      "credibility_score": 94,
      "sentiment": "positive",
      "is_breaking": false,
      "is_trending": false
    }
    ```
    """,
    responses={
        200: {
            "description": "Successfully retrieved article",
            "content": {
                "application/json": {
                    "example": {
                        "id": "123e4567-e89b-12d3-a456-426614174000",
                        "title": "Major Technology Companies Report Record Q4 Earnings",
                        "source": "Reuters",
                        "category": "Technology",
                        "summary": "Leading tech giants have announced better-than-expected quarterly results...",
                        "image_url": "https://example.com/image.jpg",
                        "article_url": "https://example.com/article",
                        "timestamp": "2 min ago",
                        "credibility_score": 94,
                        "sentiment": "positive",
                        "is_breaking": False,
                        "is_trending": False
                    }
                }
            }
        },
        404: {
            "description": "Article not found",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Article with ID '123e4567-e89b-12d3-a456-426614174000' not found"
                    }
                }
            }
        },
        500: {
            "description": "Internal Server Error",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Failed to fetch article"
                    }
                }
            }
        }
    }
)
async def get_article(
    article_id: str,
    db: Session = Depends(get_db_session)
):
    try:
        # Query article by ID - defer breaking_news_priority
        db_article = db.query(ArticleModel).options(
            defer(ArticleModel.breaking_news_priority)
        ).filter(ArticleModel.id == article_id).first()
        
        if not db_article:
            raise HTTPException(status_code=404, detail=f"Article with ID '{article_id}' not found")
        
        # Convert to schema
        article = _convert_db_article_to_schema(db_article)
        
        logger.info(f"Retrieved article: {article_id}")
        return article
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching article {article_id}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to fetch article")

