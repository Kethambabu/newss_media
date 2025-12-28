"""
Analytics API Routes
Endpoints for dashboard analytics and statistics

Phase 3.5: Analytics Endpoints Implementation
"""

from fastapi import APIRouter, HTTPException, Query, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, case, desc
from typing import List, Optional
from datetime import datetime, timedelta
from app.api.schemas import (
    StatsCard, TrendDataPoint, CategoryData, 
    SentimentData, SentimentAnalysisResponse, TrendingTopic, SentimentTopicData
)
from app.database.connection import get_db_session
from app.database.models import (
    Article as ArticleModel, 
    Verification as VerificationModel,
    Trend as TrendModel,
    SentimentEnum,
    VerdictEnum
)
from app.utils.logger import get_logger

logger = get_logger("analytics_api")
router = APIRouter()


def _format_number(num: int) -> str:
    """Format number with commas (e.g., 12847 -> '12,847')"""
    return f"{num:,}"


def _calculate_percentage_change(current: int, previous: int) -> tuple[str, str]:
    """
    Calculate percentage change between current and previous values
    
    Returns:
        tuple: (change_string, trend) e.g., ("+12.5%", "up") or ("-3.1%", "down")
    """
    if previous == 0:
        if current > 0:
            return ("+100%", "up")
        return ("0%", "up")
    
    change = ((current - previous) / previous) * 100
    if change >= 0:
        return (f"+{change:.1f}%", "up")
    else:
        return (f"{change:.1f}%", "down")


@router.get(
    "/stats",
    response_model=List[StatsCard],
    summary="Get Dashboard Statistics",
    description="""
    Get dashboard statistics with percentage changes.
    
    Returns statistics cards for the dashboard showing:
    - **Total Articles Analyzed**: Count of all articles processed (last 24h vs previous 24h)
    - **High Credibility Articles**: Articles with credibility score >= 70
    - **Fake News Detected**: Number of articles verified as fake
    - **Trending Topics**: Count of currently trending topics
    
    Each stat card includes:
    - Current value (formatted with commas)
    - Percentage change from previous period
    - Trend direction (up/down)
    
    **Time Periods:**
    - Current period: Last 24 hours
    - Previous period: 24-48 hours ago
    
    **Example Request:**
    ```
    GET /api/v1/analytics/stats
    ```
    
    **Example Response:**
    ```json
    [
      {
        "label": "Total Articles Analyzed",
        "value": "1,247",
        "change": "+12.5%",
        "trend": "up"
      },
      {
        "label": "High Credibility Articles",
        "value": "892",
        "change": "+8.3%",
        "trend": "up"
      },
      {
        "label": "Fake News Detected",
        "value": "45",
        "change": "-5.2%",
        "trend": "down"
      },
      {
        "label": "Trending Topics",
        "value": "12",
        "change": "+20.0%",
        "trend": "up"
      }
    ]
    ```
    """,
    responses={
        200: {
            "description": "Successfully retrieved statistics",
            "content": {
                "application/json": {
                    "example": [
                        {
                            "label": "Total Articles Analyzed",
                            "value": "1,247",
                            "change": "+12.5%",
                            "trend": "up"
                        },
                        {
                            "label": "High Credibility Articles",
                            "value": "892",
                            "change": "+8.3%",
                            "trend": "up"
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
                        "detail": "Failed to fetch statistics"
                    }
                }
            }
        }
    }
)
async def get_stats(
    db: Session = Depends(get_db_session)
):
    try:
        logger.info("Fetching dashboard statistics")
        
        # Current period (last 24 hours)
        now = datetime.utcnow()
        current_period_start = now - timedelta(hours=24)
        
        # Previous period (24-48 hours ago)
        previous_period_start = now - timedelta(hours=48)
        previous_period_end = current_period_start
        
        # 1. Total Articles Analyzed
        total_current = db.query(func.count(ArticleModel.id)).filter(
            ArticleModel.created_at >= current_period_start
        ).scalar() or 0
        
        total_previous = db.query(func.count(ArticleModel.id)).filter(
            and_(
                ArticleModel.created_at >= previous_period_start,
                ArticleModel.created_at < previous_period_end
            )
        ).scalar() or 0
        
        total_change, total_trend = _calculate_percentage_change(total_current, total_previous)
        
        # 2. High Credibility Count (credibility_score >= 70)
        high_cred_current = db.query(func.count(ArticleModel.id)).filter(
            and_(
                ArticleModel.created_at >= current_period_start,
                ArticleModel.credibility_score >= 70
            )
        ).scalar() or 0
        
        high_cred_previous = db.query(func.count(ArticleModel.id)).filter(
            and_(
                ArticleModel.created_at >= previous_period_start,
                ArticleModel.created_at < previous_period_end,
                ArticleModel.credibility_score >= 70
            )
        ).scalar() or 0
        
        high_cred_change, high_cred_trend = _calculate_percentage_change(high_cred_current, high_cred_previous)
        
        # 3. Fake News Detected Count (verdict = 'fake')
        fake_current = db.query(func.count(VerificationModel.id)).filter(
            and_(
                VerificationModel.created_at >= current_period_start,
                VerificationModel.verdict == VerdictEnum.FAKE
            )
        ).scalar() or 0
        
        fake_previous = db.query(func.count(VerificationModel.id)).filter(
            and_(
                VerificationModel.created_at >= previous_period_start,
                VerificationModel.created_at < previous_period_end,
                VerificationModel.verdict == VerdictEnum.FAKE
            )
        ).scalar() or 0
        
        fake_change, fake_trend = _calculate_percentage_change(fake_current, fake_previous)
        
        # 4. Trending Topics Count
        trending_current = db.query(func.count(TrendModel.id)).filter(
            and_(
                TrendModel.updated_at >= current_period_start,
                TrendModel.is_hot == True
            )
        ).scalar() or 0
        
        trending_previous = db.query(func.count(TrendModel.id)).filter(
            and_(
                TrendModel.updated_at >= previous_period_start,
                TrendModel.updated_at < previous_period_end,
                TrendModel.is_hot == True
            )
        ).scalar() or 0
        
        trending_change, trending_trend = _calculate_percentage_change(trending_current, trending_previous)
        
        # Build stats cards
        stats = [
            StatsCard(
                label="Total Articles Analyzed",
                value=_format_number(total_current),
                change=total_change,
                trend=total_trend
            ),
            StatsCard(
                label="High Credibility Articles",
                value=_format_number(high_cred_current),
                change=high_cred_change,
                trend=high_cred_trend
            ),
            StatsCard(
                label="Fake News Detected",
                value=_format_number(fake_current),
                change=fake_change,
                trend=fake_trend
            ),
            StatsCard(
                label="Trending Topics",
                value=_format_number(trending_current),
                change=trending_change,
                trend=trending_trend
            )
        ]
        
        logger.info(f"Retrieved {len(stats)} statistics cards")
        return stats
        
    except Exception as e:
        logger.error(f"Error fetching statistics: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to fetch statistics")


@router.get("/trends", response_model=List[TrendingTopic])
async def get_trends(
    limit: int = Query(10, ge=1, le=50, description="Number of trending topics to return"),
    db: Session = Depends(get_db_session)
):
    """
    Get trending topics
    
    Returns trending topics with mention counts and sentiment.
    """
    try:
        logger.info(f"Fetching trending topics: limit={limit}")
        
        # Check if trends table exists by trying a simple query
        try:
            # Query trending topics, ordered by mentions (descending)
            db_trends = db.query(TrendModel).filter(
                TrendModel.is_hot == True
            ).order_by(
                desc(TrendModel.mentions)
            ).limit(limit).all()
        except Exception as table_error:
            # Table might not exist or query failed
            error_str = str(table_error).lower()
            if "doesn't exist" in error_str or "table" in error_str or "unknown column" in error_str:
                logger.warning(f"Trends table may not exist or schema mismatch: {table_error}")
                # Return empty array instead of error
                return []
            else:
                # Re-raise if it's a different error
                raise
        
        if not db_trends:
            logger.info("No trending topics found")
            return []
        
        # Convert to TrendingTopic schema
        trending_topics = []
        for idx, trend in enumerate(db_trends, start=1):
            try:
                # Format change percentage
                change_pct = trend.change_percentage if hasattr(trend, 'change_percentage') and trend.change_percentage is not None else 0.0
                change_str = f"+{change_pct:.0f}%" if change_pct >= 0 else f"{change_pct:.0f}%"
                
                # Get sentiment string
                sentiment_str = "neutral"
                if hasattr(trend, 'sentiment') and trend.sentiment:
                    sentiment_str = trend.sentiment.value if hasattr(trend.sentiment, 'value') else str(trend.sentiment)
                
                trending_topics.append(TrendingTopic(
                    id=idx,
                    name=getattr(trend, 'topic', 'Unknown'),
                    mentions=getattr(trend, 'mentions', 0) or 0,
                    change=change_str,
                    sentiment=sentiment_str,
                    is_hot=getattr(trend, 'is_hot', False) or False
                ))
            except Exception as convert_error:
                logger.warning(f"Error converting trend {idx}: {convert_error}")
                continue
        
        logger.info(f"Retrieved {len(trending_topics)} trending topics")
        return trending_topics
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching trending topics: {e}", exc_info=True)
        # Return empty array instead of 500 error for better UX
        logger.warning("Returning empty array due to error - this is normal if database is empty or table doesn't exist")
        return []


@router.get("/sentiment", response_model=SentimentAnalysisResponse)
async def get_sentiment(
    db: Session = Depends(get_db_session)
):
    """
    Get sentiment analysis data
    
    Returns overall sentiment distribution and sentiment by topic breakdown.
    """
    try:
        logger.info("Fetching sentiment analysis data")
        
        # Default response for empty database or errors
        default_response = SentimentAnalysisResponse(
            overall=SentimentData(
                positive=0,
                neutral=0,
                negative=0,
                trend="up",
                change="0%"
            ),
            topics=[]
        )
        
        try:
            # Overall sentiment distribution
            total_articles = db.query(func.count(ArticleModel.id)).scalar() or 0
            
            if total_articles == 0:
                # Return default values if no articles
                logger.info("No articles found, returning default sentiment data")
                return default_response
            
            # Count by sentiment
            sentiment_counts = db.query(
                ArticleModel.sentiment,
                func.count(ArticleModel.id).label('count')
            ).group_by(ArticleModel.sentiment).all()
            
            # Initialize counts
            positive_count = 0
            neutral_count = 0
            negative_count = 0
            
            for sentiment, count in sentiment_counts:
                if sentiment == SentimentEnum.POSITIVE:
                    positive_count = count
                elif sentiment == SentimentEnum.NEUTRAL:
                    neutral_count = count
                elif sentiment == SentimentEnum.NEGATIVE:
                    negative_count = count
            
            # Calculate percentages
            positive_pct = int((positive_count / total_articles) * 100)
            neutral_pct = int((neutral_count / total_articles) * 100)
            negative_pct = int((negative_count / total_articles) * 100)
            
            # Calculate trend (compare with previous period)
            now = datetime.utcnow()
            current_period_start = now - timedelta(hours=24)
            previous_period_start = now - timedelta(hours=48)
            previous_period_end = current_period_start
            
            # Previous period positive count
            try:
                prev_positive = db.query(func.count(ArticleModel.id)).filter(
                    and_(
                        ArticleModel.created_at >= previous_period_start,
                        ArticleModel.created_at < previous_period_end,
                        ArticleModel.sentiment == SentimentEnum.POSITIVE
                    )
                ).scalar() or 0
                
                prev_total = db.query(func.count(ArticleModel.id)).filter(
                    and_(
                        ArticleModel.created_at >= previous_period_start,
                        ArticleModel.created_at < previous_period_end
                    )
                ).scalar() or 0
                
                prev_positive_pct = int((prev_positive / prev_total * 100)) if prev_total > 0 else 0
                change_pct = positive_pct - prev_positive_pct
                change_str = f"+{change_pct}%" if change_pct >= 0 else f"{change_pct}%"
                trend = "up" if change_pct >= 0 else "down"
            except Exception as trend_error:
                logger.warning(f"Error calculating trend: {trend_error}, using defaults")
                change_str = "0%"
                trend = "up"
            
            # Sentiment by topic breakdown (from trending topics)
            topics = []
            try:
                topic_sentiments = db.query(TrendModel).filter(
                    TrendModel.sentiment.isnot(None)
                ).order_by(desc(TrendModel.mentions)).limit(10).all()
                
                for trend_item in topic_sentiments:
                    try:
                        # For each topic, count articles with that sentiment
                        sentiment_val = trend_item.sentiment.value if trend_item.sentiment else "neutral"
                        
                        # Estimate counts based on trend mentions and sentiment distribution
                        total_mentions = getattr(trend_item, 'mentions', 0) or 0
                        topic_name = getattr(trend_item, 'topic', 'Unknown')
                        
                        if sentiment_val == "positive":
                            topics.append({
                                "topic": topic_name,
                                "positive": total_mentions,
                                "neutral": 0,
                                "negative": 0
                            })
                        elif sentiment_val == "neutral":
                            topics.append({
                                "topic": topic_name,
                                "positive": 0,
                                "neutral": total_mentions,
                                "negative": 0
                            })
                        else:
                            topics.append({
                                "topic": topic_name,
                                "positive": 0,
                                "neutral": 0,
                                "negative": total_mentions
                            })
                    except Exception as topic_error:
                        logger.warning(f"Error processing topic: {topic_error}")
                        continue
            except Exception as topics_error:
                # Trends table might not exist - that's OK
                logger.info(f"Could not fetch topic sentiments (this is normal if trends table doesn't exist): {topics_error}")
                topics = []
            
            topic_data = [SentimentTopicData(**t) for t in topics]
            
            result = SentimentAnalysisResponse(
                overall=SentimentData(
                    positive=positive_pct,
                    neutral=neutral_pct,
                    negative=negative_pct,
                    trend=trend,
                    change=change_str
                ),
                topics=topic_data
            )
            
            logger.info(f"Retrieved sentiment analysis: {positive_pct}% positive, {neutral_pct}% neutral, {negative_pct}% negative")
            return result
            
        except Exception as db_error:
            # Database query error - return default instead of 500
            error_str = str(db_error).lower()
            if "doesn't exist" in error_str or "table" in error_str or "unknown column" in error_str:
                logger.warning(f"Database table/column issue (this is normal if database is empty or schema incomplete): {db_error}")
                return default_response
            else:
                # Re-raise if it's a different error
                raise
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching sentiment analysis: {e}", exc_info=True)
        # Return default response instead of 500 error for better UX
        logger.warning("Returning default sentiment data due to error - this is normal if database is empty")
        return SentimentAnalysisResponse(
            overall=SentimentData(
                positive=0,
                neutral=0,
                negative=0,
                trend="up",
                change="0%"
            ),
            topics=[]
        )


@router.get("/categories", response_model=List[CategoryData])
async def get_categories(
    db: Session = Depends(get_db_session)
):
    """
    Get category distribution data
    
    Returns category distribution for pie chart visualization.
    """
    try:
        logger.info("Fetching category distribution")
        
        # Count articles by category
        category_counts = db.query(
            ArticleModel.category,
            func.count(ArticleModel.id).label('count')
        ).filter(
            ArticleModel.category.isnot(None)
        ).group_by(ArticleModel.category).all()
        
        if not category_counts:
            logger.info("No categories found")
            return []
        
        # Calculate total
        total = sum(count for _, count in category_counts)
        
        if total == 0:
            return []
        
        # Color palette for categories
        colors = [
            "hsl(187, 100%, 50%)",  # Technology
            "hsl(0, 100%, 50%)",     # Politics
            "hsl(120, 100%, 50%)",   # Business
            "hsl(240, 100%, 50%)",   # Health
            "hsl(30, 100%, 50%)",    # Sports
            "hsl(300, 100%, 50%)",   # Entertainment
            "hsl(60, 100%, 50%)",    # Science
            "hsl(180, 100%, 50%)",   # World
        ]
        
        # Convert to CategoryData schema
        categories = []
        for idx, (category, count) in enumerate(category_counts):
            percentage = int((count / total) * 100)
            color = colors[idx % len(colors)] if idx < len(colors) else None
            
            categories.append(CategoryData(
                name=category or "Uncategorized",
                value=percentage,
                color=color
            ))
        
        # Sort by value (descending)
        categories.sort(key=lambda x: x.value, reverse=True)
        
        logger.info(f"Retrieved {len(categories)} categories")
        return categories
        
    except Exception as e:
        logger.error(f"Error fetching category distribution: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to fetch category distribution")


@router.get("/trend-chart", response_model=List[TrendDataPoint])
async def get_trend_chart(
    period: str = Query("hourly", description="Time period: 'hourly' or 'daily'"),
    db: Session = Depends(get_db_session)
):
    """
    Get trend chart time-series data
    
    Returns time-series data aggregated by time periods (hourly or daily).
    """
    try:
        logger.info(f"Fetching trend chart data: period={period}")
        
        # Validate period
        if period not in ["hourly", "daily"]:
            raise HTTPException(
                status_code=400,
                detail="Period must be 'hourly' or 'daily'"
            )
        
        # Determine time range and aggregation
        if period == "hourly":
            # Last 24 hours, grouped by hour
            time_range = timedelta(hours=24)
            time_format = "%Y-%m-%d %H:00"
            time_label_format = "%H:00"
        else:
            # Last 30 days, grouped by day
            time_range = timedelta(days=30)
            time_format = "%Y-%m-%d"
            time_label_format = "%m/%d"
        
        end_time = datetime.utcnow()
        start_time = end_time - time_range
        
        # Query articles grouped by time period
        # For each time period, count articles by credibility status
        # We'll use created_at for grouping
        
        # Get all articles in time range
        articles = db.query(ArticleModel).filter(
            and_(
                ArticleModel.created_at >= start_time,
                ArticleModel.created_at <= end_time
            )
        ).all()
        
        # Group by time period
        time_buckets = {}
        
        for article in articles:
            # Determine time bucket
            if period == "hourly":
                bucket_time = article.created_at.replace(minute=0, second=0, microsecond=0)
            else:
                bucket_time = article.created_at.replace(hour=0, minute=0, second=0, microsecond=0)
            
            if bucket_time not in time_buckets:
                time_buckets[bucket_time] = {
                    "credible": 0,
                    "fake": 0,
                    "neutral": 0
                }
            
            # Categorize article
            credibility = article.credibility_score or 0
            if credibility >= 70:
                time_buckets[bucket_time]["credible"] += 1
            elif credibility < 50:
                time_buckets[bucket_time]["fake"] += 1
            else:
                time_buckets[bucket_time]["neutral"] += 1
        
        # Convert to TrendDataPoint list
        data_points = []
        sorted_times = sorted(time_buckets.keys())
        
        for time_bucket in sorted_times:
            bucket_data = time_buckets[time_bucket]
            time_label = time_bucket.strftime(time_label_format)
            
            # For the last bucket, use "Now" label
            if time_bucket == sorted_times[-1]:
                time_label = "Now"
            
            data_points.append(TrendDataPoint(
                time=time_label,
                credible=bucket_data["credible"],
                fake=bucket_data["fake"],
                neutral=bucket_data["neutral"]
            ))
        
        # If no data, return empty list or default data points
        if not data_points:
            logger.info("No trend chart data found")
            return []
        
        logger.info(f"Retrieved {len(data_points)} trend chart data points")
        return data_points
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching trend chart data: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to fetch trend chart data")

