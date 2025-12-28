"""
NewsAPI.org Client
Handles fetching news articles from NewsAPI.org
"""

import httpx
import time
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from app.config import settings
from app.utils.logger import get_logger

logger = get_logger("news_api")


class NewsAPIClient:
    """Client for NewsAPI.org"""
    
    def __init__(self):
        """Initialize NewsAPI client"""
        self.api_key = settings.news_api_key
        self.base_url = settings.news_api_base_url
        self.client = httpx.Client(
            base_url=self.base_url,
            timeout=30.0,
            headers={
                "X-API-Key": self.api_key
            }
        )
        self._last_request_time = None
        self._min_request_interval = 1.0  # Minimum 1 second between requests (free tier)
        self._initialized = False
    
    def initialize(self) -> bool:
        """
        Initialize NewsAPI client
        
        Returns:
            bool: True if successful
        """
        if not self.api_key:
            logger.warning("NewsAPI key not configured")
            return False
        
        self._initialized = True
        logger.info("NewsAPI client initialized")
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
        page_size: int = 100,
        page: int = 1,
        language: str = "en"
    ) -> Optional[Dict[str, Any]]:
        """
        Fetch articles from NewsAPI
        
        Args:
            category: Article category (business, entertainment, general, health, science, sports, technology)
            country: Country code (us, gb, etc.)
            page_size: Number of articles per page (max 100)
            page: Page number
            language: Language code (default: en)
        
        Returns:
            API response dictionary or None if failed
        """
        if not self._initialized:
            logger.error("NewsAPI client not initialized")
            return None
        
        self._rate_limit()
        
        # Build endpoint based on parameters
        if category:
            endpoint = "/top-headlines"
            params = {
                "category": category,
                "pageSize": min(page_size, 100),
                "page": page,
                "language": language
            }
            if country:
                params["country"] = country
        else:
            # Use everything endpoint for general news
            endpoint = "/everything"
            params = {
                "pageSize": min(page_size, 100),
                "page": page,
                "language": language,
                "sortBy": "publishedAt"
            }
        
        try:
            response = self.client.get(endpoint, params=params)
            
            if response.status_code == 200:
                data = response.json()
                logger.info(f"Fetched {len(data.get('articles', []))} articles from NewsAPI")
                return data
            elif response.status_code == 429:
                logger.warning("NewsAPI rate limit exceeded")
                return None
            else:
                logger.error(f"NewsAPI error: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Failed to fetch from NewsAPI: {e}")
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
            limit: Maximum number of articles to fetch
        
        Returns:
            List of article dictionaries
        """
        articles = []
        page = 1
        page_size = min(limit, 100)
        
        while len(articles) < limit:
            response = self.fetch_articles(
                category=category,
                page_size=page_size,
                page=page
            )
            
            if not response or "articles" not in response:
                break
            
            batch_articles = response.get("articles", [])
            if not batch_articles:
                break
            
            articles.extend(batch_articles)
            
            # Check if there are more pages
            total_results = response.get("totalResults", 0)
            if len(articles) >= total_results or len(articles) >= limit:
                break
            
            page += 1
        
        return articles[:limit]
    
    def search_by_query(
        self,
        query: str,
        limit: int = 20,
        language: str = "en",
        sort_by: str = "publishedAt"
    ) -> List[Dict[str, Any]]:
        """
        Search articles by query using NewsAPI /everything endpoint
        
        Args:
            query: Search query string
            limit: Maximum number of articles to fetch (max 100)
            language: Language code (default: en)
            sort_by: Sort order (publishedAt, relevancy, popularity)
        
        Returns:
            List of article dictionaries
        """
        if not self._initialized:
            logger.error("NewsAPI client not initialized")
            return []
        
        if not query or not query.strip():
            logger.warning("Empty query provided for search")
            return []
        
        self._rate_limit()
        
        articles = []
        page = 1
        page_size = min(limit, 100)
        
        try:
            while len(articles) < limit:
                endpoint = "/everything"
                params = {
                    "q": query,
                    "pageSize": page_size,
                    "page": page,
                    "language": language,
                    "sortBy": sort_by
                }
                
                response = self.client.get(endpoint, params=params)
                
                if response.status_code == 200:
                    data = response.json()
                    batch_articles = data.get("articles", [])
                    
                    if not batch_articles:
                        break
                    
                    articles.extend(batch_articles)
                    
                    # Check if there are more pages
                    total_results = data.get("totalResults", 0)
                    if len(articles) >= total_results or len(articles) >= limit:
                        break
                    
                    page += 1
                elif response.status_code == 429:
                    logger.warning("NewsAPI rate limit exceeded for search")
                    break
                else:
                    logger.error(f"NewsAPI search error: {response.status_code} - {response.text}")
                    break
                    
        except Exception as e:
            logger.error(f"Failed to search NewsAPI: {e}")
        
        logger.info(f"Found {len(articles)} articles for query: '{query[:50]}...'")
        return articles[:limit]
    
    def close(self):
        """Close HTTP client"""
        if self.client:
            self.client.close()
            self._initialized = False


# Global NewsAPI client instance
news_api_client = NewsAPIClient()

