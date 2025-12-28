"""
NewsData.io Client
Fallback client for fetching news articles from NewsData.io
"""

import httpx
import time
from typing import Dict, Any, List, Optional
from app.config import settings
from app.utils.logger import get_logger

logger = get_logger("news_data")


class NewsDataClient:
    """Client for NewsData.io (fallback)"""
    
    def __init__(self):
        """Initialize NewsData client"""
        self.api_key = settings.news_data_api_key
        self.base_url = settings.news_data_base_url
        self.client = httpx.Client(
            base_url=self.base_url,
            timeout=30.0
        )
        self._last_request_time = None
        self._min_request_interval = 1.0
        self._initialized = False
    
    def initialize(self) -> bool:
        """
        Initialize NewsData client
        
        Returns:
            bool: True if successful
        """
        if not self.api_key:
            logger.warning("NewsData.io key not configured")
            return False
        
        self._initialized = True
        logger.info("NewsData.io client initialized")
        return True
    
    def _rate_limit(self):
        """Enforce rate limiting"""
        if self._last_request_time:
            elapsed = time.time() - self._last_request_time
            if elapsed < self._min_request_interval:
                wait_time = self._min_request_interval - elapsed
                time.sleep(wait_time)
        
        self._last_request_time = time.time()
    
    def fetch_articles(
        self,
        category: Optional[str] = None,
        country: Optional[str] = None,
        language: str = "en",
        page: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Fetch articles from NewsData.io
        
        Args:
            category: Article category
            country: Country code
            language: Language code
            page: Next page token (for pagination)
        
        Returns:
            API response dictionary or None if failed
        """
        if not self._initialized:
            logger.error("NewsData.io client not initialized")
            return None
        
        self._rate_limit()
        
        params = {
            "apikey": self.api_key,
            "language": language
        }
        
        if category:
            params["category"] = category
        if country:
            params["country"] = country
        if page:
            params["page"] = page
        
        try:
            response = self.client.get("/news", params=params)
            
            if response.status_code == 200:
                data = response.json()
                logger.info(f"Fetched {len(data.get('results', []))} articles from NewsData.io")
                return data
            elif response.status_code == 429:
                logger.warning("NewsData.io rate limit exceeded")
                return None
            else:
                logger.error(f"NewsData.io error: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Failed to fetch from NewsData.io: {e}")
            return None
    
    def fetch_latest(
        self,
        category: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Fetch latest articles
        
        Args:
            category: Optional category filter
            limit: Maximum number of articles
        
        Returns:
            List of article dictionaries
        """
        articles = []
        next_page = None
        
        while len(articles) < limit:
            response = self.fetch_articles(
                category=category,
                page=next_page
            )
            
            if not response or "results" not in response:
                break
            
            batch_articles = response.get("results", [])
            if not batch_articles:
                break
            
            articles.extend(batch_articles)
            
            # Check for next page
            next_page = response.get("nextPage")
            if not next_page or len(articles) >= limit:
                break
        
        return articles[:limit]
    
    def search_by_query(
        self,
        query: str,
        limit: int = 20,
        language: str = "en"
    ) -> List[Dict[str, Any]]:
        """
        Search articles by query using NewsData.io
        
        Args:
            query: Search query string
            limit: Maximum number of articles
            language: Language code (default: en)
        
        Returns:
            List of article dictionaries
        """
        if not self._initialized:
            logger.error("NewsData.io client not initialized")
            return []
        
        if not query or not query.strip():
            logger.warning("Empty query provided for search")
            return []
        
        self._rate_limit()
        
        articles = []
        next_page = None
        
        try:
            while len(articles) < limit:
                params = {
                    "apikey": self.api_key,
                    "q": query,
                    "language": language
                }
                
                if next_page:
                    params["page"] = next_page
                
                response = self.client.get("/news", params=params)
                
                if response.status_code == 200:
                    data = response.json()
                    batch_articles = data.get("results", [])
                    
                    if not batch_articles:
                        break
                    
                    articles.extend(batch_articles)
                    
                    # Check for next page
                    next_page = data.get("nextPage")
                    if not next_page or len(articles) >= limit:
                        break
                elif response.status_code == 429:
                    logger.warning("NewsData.io rate limit exceeded for search")
                    break
                else:
                    logger.error(f"NewsData.io search error: {response.status_code} - {response.text}")
                    break
                    
        except Exception as e:
            logger.error(f"Failed to search NewsData.io: {e}")
        
        logger.info(f"Found {len(articles)} articles for query: '{query[:50]}...'")
        return articles[:limit]
    
    def close(self):
        """Close HTTP client"""
        if self.client:
            self.client.close()
            self._initialized = False


# Global NewsData client instance
news_data_client = NewsDataClient()

