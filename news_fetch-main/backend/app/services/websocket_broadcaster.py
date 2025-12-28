"""
WebSocket Broadcaster Helper
Helper functions to broadcast events when articles are processed
"""

from typing import Dict, Any
from app.services.websocket_manager import (
    broadcast_new_article,
    broadcast_breaking_news,
    broadcast_stats_update
)
from app.utils.logger import get_logger

logger = get_logger("websocket_broadcaster")


async def notify_new_article(article: Dict[str, Any]):
    """
    Notify all WebSocket clients about a new article
    
    This should be called when a new article is processed and saved to the database.
    
    Args:
        article: Article dictionary with fields:
            - id: Article ID
            - title: Article title
            - source: News source
            - category: Article category
            - summary: Article summary
            - image_url: Image URL
            - article_url: Article URL
            - credibility_score: Credibility score (0-100)
            - sentiment: Sentiment (positive/neutral/negative)
            - is_breaking: Whether it's breaking news
            - published_at: Publication timestamp
    """
    try:
        # Prepare article data for broadcast
        article_data = {
            "id": article.get("id"),
            "title": article.get("title"),
            "source": article.get("source"),
            "category": article.get("category"),
            "summary": article.get("summary"),
            "image_url": article.get("image_url"),
            "article_url": article.get("article_url"),
            "credibility_score": article.get("credibility_score"),
            "sentiment": article.get("sentiment"),
            "is_breaking": article.get("is_breaking", False),
            "published_at": article.get("published_at"),
            "timestamp": article.get("created_at") or article.get("published_at")
        }
        
        # Broadcast new article
        await broadcast_new_article(article_data)
        
        # If it's breaking news, also send breaking news alert
        if article.get("is_breaking", False):
            priority = article.get("breaking_news_priority", "medium")
            if isinstance(priority, str):
                priority = priority.lower()
            else:
                # If it's an enum, get the value
                priority = getattr(priority, "value", "medium") if hasattr(priority, "value") else "medium"
            
            await broadcast_breaking_news(article_data, priority=priority)
            logger.info(f"Broadcasted breaking news alert for article: {article.get('id')}")
        
    except Exception as e:
        logger.error(f"Error broadcasting new article: {e}", exc_info=True)


async def notify_stats_update():
    """
    Notify all WebSocket clients about statistics update
    
    This should be called periodically or when statistics change significantly.
    """
    try:
        # Get current statistics (you can customize this)
        stats_data = {
            "message": "Statistics updated",
            "timestamp": None  # Will be set by broadcast function
        }
        
        await broadcast_stats_update(stats_data)
        logger.info("Broadcasted statistics update")
        
    except Exception as e:
        logger.error(f"Error broadcasting stats update: {e}", exc_info=True)

