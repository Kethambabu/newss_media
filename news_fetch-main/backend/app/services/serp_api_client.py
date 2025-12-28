"""
Serp API Client
Handles fetching news articles from Serp API (Google News Search)
"""

import httpx
import time
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from app.config import settings
from app.utils.logger import get_logger

logger = get_logger("serp_api")


class SerpAPIClient:
    """Client for Serp API (Google News Search)"""
    
    def __init__(self):
        """Initialize Serp API client"""
        self.api_key = settings.serp_api_key
        self.base_url = settings.serp_base_url
        self.client = httpx.Client(
            timeout=30.0
        )
        self._last_request_time = None
        self._min_request_interval = 1.0  # Minimum 1 second between requests
        self._initialized = False
    
    def initialize(self) -> bool:
        """
        Initialize Serp API client
        
        Returns:
            bool: True if successful
        """
        if not self.api_key:
            logger.warning("Serp API key not configured")
            return False
        
        self._initialized = True
        logger.info("Serp API client initialized")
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
        Fetch articles from Serp API (Google News)
        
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
            logger.error("Serp API client not initialized")
            return None
        
        self._rate_limit()
        
        # Build query based on category
        query = category if category else "latest news"
        
        # Map category to Google News query
        category_map = {
            "business": "business news",
            "entertainment": "entertainment news",
            "general": "latest news",
            "health": "health news",
            "science": "science news",
            "sports": "sports news",
            "technology": "technology news"
        }
        
        query = category_map.get(category.lower() if category else "general", query)
        
        # Build location parameter
        location = country if country else "United States"
        
        try:
            params = {
                "api_key": self.api_key,
                "engine": "google",
                "q": query,
                "tbm": "nws",  # News search
                "location": location,
                "hl": language,
                "gl": country if country else "us",
                "num": min(page_size, 100)
            }
            
            response = self.client.get(f"{self.base_url}/search", params=params)
            
            if response.status_code == 200:
                data = response.json()
                # Convert Serp API format to NewsAPI-like format
                articles = self._convert_serp_to_articles(data)
                logger.info(f"Fetched {len(articles)} articles from Serp API")
                return {
                    "status": "ok",
                    "totalResults": len(articles),
                    "articles": articles
                }
            elif response.status_code == 429:
                logger.warning("Serp API rate limit exceeded")
                return None
            else:
                logger.error(f"Serp API error: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Failed to fetch from Serp API: {e}")
            return None
    
    def _convert_serp_to_articles(self, serp_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Convert Serp API response to NewsAPI-like format
        
        Args:
            serp_data: Serp API response dictionary
        
        Returns:
            List of article dictionaries in NewsAPI format
        """
        articles = []
        news_results = serp_data.get("news_results", [])
        
        for item in news_results:
            article = {
                "title": item.get("title", ""),
                "description": item.get("snippet", ""),
                "url": item.get("link", ""),
                "urlToImage": item.get("thumbnail", ""),
                "publishedAt": item.get("date", ""),
                "source": {
                    "name": item.get("source", "Unknown"),
                    "id": None
                },
                "author": None,
                "content": item.get("snippet", "")
            }
            articles.append(article)
        
        return articles
    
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
        Search articles by query using Serp API
        
        Args:
            query: Search query string
            limit: Maximum number of articles to fetch (max 100)
            language: Language code (default: en)
            sort_by: Sort order (not directly supported by Serp API, but we'll use relevance)
        
        Returns:
            List of article dictionaries
        """
        if not self._initialized:
            logger.error("Serp API client not initialized")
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
                params = {
                    "api_key": self.api_key,
                    "engine": "google",
                    "q": query,
                    "tbm": "nws",  # News search
                    "hl": language,
                    "gl": "us",
                    "num": page_size
                }
                
                response = self.client.get(f"{self.base_url}/search", params=params)
                
                if response.status_code == 200:
                    data = response.json()
                    batch_articles = self._convert_serp_to_articles(data)
                    
                    if not batch_articles:
                        break
                    
                    articles.extend(batch_articles)
                    
                    # Serp API doesn't support pagination the same way, so we break after first page
                    # For more results, you'd need to use the 'start' parameter
                    break
                elif response.status_code == 429:
                    logger.warning("Serp API rate limit exceeded for search")
                    break
                else:
                    logger.error(f"Serp API search error: {response.status_code} - {response.text}")
                    break
                    
        except Exception as e:
            logger.error(f"Failed to search Serp API: {e}")
        
        logger.info(f"Found {len(articles)} articles for query: '{query[:50]}...'")
        return articles[:limit]
    
    def close(self):
        """Close HTTP client"""
        if self.client:
            self.client.close()
            self._initialized = False


# Global Serp API client instance
serp_api_client = SerpAPIClient()

