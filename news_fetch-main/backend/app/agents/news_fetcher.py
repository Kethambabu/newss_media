"""
News Fetcher Agent
Fetches and normalizes news articles from News APIs
"""

import uuid
import re
from typing import Dict, Any, List, Optional
from datetime import datetime
from app.agents.base_agent import BaseAgent
from app.services.serp_api_client import serp_api_client
from app.services.news_data_client import news_data_client
from app.services.pinecone_service import pinecone_service
from app.services.embedding_service import embedding_service
from app.utils.logger import get_logger
from app.utils.helpers import generate_uuid, calculate_time_ago

# Lazy imports for database to avoid Python 3.13 compatibility issues
# These will be imported only when needed

logger = get_logger("news_fetcher")


class NewsFetcherAgent(BaseAgent):
    """Agent for fetching and processing news articles"""
    
    def __init__(self):
        """Initialize News Fetcher Agent"""
        super().__init__(
            name="NewsFetcher",
            role="news_fetcher",
            agent_type="general",
            max_retries=3
        )
        self.serp_api = serp_api_client
        self.news_data = news_data_client
        self.pinecone = pinecone_service
        self.embedding_service = embedding_service
    
    def initialize(self) -> bool:
        """
        Initialize the agent and services
        
        Returns:
            bool: True if successful
        """
        # Initialize base agent
        if not super().initialize():
            return False
        
        # Initialize news API clients
        self.serp_api.initialize()
        self.news_data.initialize()
        
        logger.info("News Fetcher Agent initialized successfully")
        return True
    
    def fetch_articles(
        self,
        category: Optional[str] = None,
        limit: int = 100,
        use_fallback: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Fetch articles from news APIs
        
        Args:
            category: Optional category filter
            limit: Maximum number of articles
            use_fallback: Use NewsData.io if NewsAPI fails
        
        Returns:
            List of normalized article dictionaries
        """
        logger.info(f"Fetching articles: category={category}, limit={limit}")
        
        # Try Serp API first
        articles = []
        try:
            raw_articles = self.serp_api.fetch_latest(category=category, limit=limit)
            if raw_articles:
                articles = [self._normalize_serp_article(article) for article in raw_articles]
                logger.info(f"Fetched {len(articles)} articles from Serp API")
        except Exception as e:
            logger.warning(f"Serp API fetch failed: {e}")
            if use_fallback:
                logger.info("Trying NewsData.io as fallback...")
                try:
                    raw_articles = self.news_data.fetch_latest(category=category, limit=limit)
                    if raw_articles:
                        articles = [self._normalize_newsdata_article(article) for article in raw_articles]
                        logger.info(f"Fetched {len(articles)} articles from NewsData.io")
                except Exception as e2:
                    logger.error(f"NewsData.io fetch also failed: {e2}")
        
        return articles
    
    def _normalize_serp_article(self, raw_article: Dict[str, Any]) -> Dict[str, Any]:
        """
        Normalize Serp API article format
        
        Args:
            raw_article: Raw article from Serp API
        
        Returns:
            Normalized article dictionary
        """
        # Extract and clean data
        title = self._clean_text(raw_article.get("title", ""))
        description = self._clean_text(raw_article.get("description", ""))
        content = self._clean_text(raw_article.get("content", ""))
        
        # Use description as summary if available
        summary = description or content[:200] + "..." if content else ""
        
        # Extract source
        source_info = raw_article.get("source", {})
        if isinstance(source_info, dict):
            source = source_info.get("name", "Unknown")
        else:
            source = str(source_info) if source_info else "Unknown"
        
        # Extract published date
        published_str = raw_article.get("publishedAt", "")
        published_at = self._parse_date(published_str)
        
        # Extract URLs
        url = raw_article.get("url", "")
        image_url = raw_article.get("urlToImage", "")
        
        # Extract author
        author = raw_article.get("author", "")
        
        return {
            "title": title,
            "source": source,
            "content": content or description,
            "summary": summary,
            "image_url": image_url,
            "article_url": url,
            "published_at": published_at,
            "author": author,
            "raw_data": raw_article  # Keep for reference
        }
    
    def _normalize_newsdata_article(self, raw_article: Dict[str, Any]) -> Dict[str, Any]:
        """
        Normalize NewsData.io article format
        
        Args:
            raw_article: Raw article from NewsData.io
        
        Returns:
            Normalized article dictionary
        """
        title = self._clean_text(raw_article.get("title", ""))
        description = self._clean_text(raw_article.get("description", ""))
        content = self._clean_text(raw_article.get("content", ""))
        
        summary = description or content[:200] + "..." if content else ""
        
        source = raw_article.get("source_id", "Unknown")
        
        published_str = raw_article.get("pubDate", "")
        published_at = self._parse_date(published_str)
        
        url = raw_article.get("link", "")
        image_url = raw_article.get("image_url", "")
        
        category = raw_article.get("category", [])
        if isinstance(category, list) and category:
            category = category[0]
        else:
            category = "general"
        
        return {
            "title": title,
            "source": source,
            "category": category,
            "content": content or description,
            "summary": summary,
            "image_url": image_url,
            "article_url": url,
            "published_at": published_at,
            "author": None,
            "raw_data": raw_article
        }
    
    def _clean_text(self, text: Optional[str]) -> str:
        """
        Clean and preprocess text content
        
        Args:
            text: Raw text
        
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        # Remove HTML tags
        text = re.sub(r'<[^>]+>', '', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep basic punctuation
        text = text.strip()
        
        return text
    
    def _parse_date(self, date_str: Optional[str]) -> Optional[datetime]:
        """
        Parse date string to datetime
        
        Args:
            date_str: Date string in various formats
        
        Returns:
            Datetime object or None
        """
        if not date_str:
            return None
        
        # Try common formats
        formats = [
            "%Y-%m-%dT%H:%M:%SZ",
            "%Y-%m-%dT%H:%M:%S.%fZ",
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%d"
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        
        logger.warning(f"Could not parse date: {date_str}")
        return None
    
    def check_duplicate(self, article: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Check if article is duplicate using Pinecone
        
        Args:
            article: Article dictionary
        
        Returns:
            Duplicate article if found, None otherwise
        """
        if not self.pinecone._initialized:
            logger.warning("Pinecone not initialized, skipping duplicate check")
            return None
        
        try:
            # Generate embedding for article
            title = article.get("title", "")
            content = article.get("content", "") or article.get("summary", "")
            
            embedding = self.embedding_service.generate_article_embedding(
                title=title,
                content=content[:2000],  # Limit content length
                summary=article.get("summary")
            )
            
            if not embedding:
                logger.warning("Failed to generate embedding for duplicate check")
                return None
            
            # Check for duplicates in Pinecone
            duplicate = self.pinecone.check_duplicate(
                query_vector=embedding,
                threshold=0.95  # 95% similarity threshold
            )
            
            return duplicate
            
        except Exception as e:
            logger.error(f"Error checking duplicate: {e}")
            return None
    
    def store_article(self, article: Dict[str, Any]) -> Optional[str]:
        """
        Store article in MySQL database
        
        Args:
            article: Normalized article dictionary
        
        Returns:
            Article ID if successful, None otherwise
        """
        try:
            # Lazy import to avoid Python 3.13 compatibility issues
            from app.database.connection import get_db
            from app.database.models import Article as ArticleModel
            
            # Generate article ID
            article_id = generate_uuid()
            
            # Create database article object
            db_article = ArticleModel(
                id=article_id,
                title=article.get("title", ""),
                source=article.get("source"),
                category=article.get("category"),
                content=article.get("content"),
                summary=article.get("summary"),
                image_url=article.get("image_url"),
                article_url=article.get("article_url"),
                published_at=article.get("published_at"),
                author=article.get("author")
            )
            
            # Store in database
            with get_db() as db:
                db.add(db_article)
                db.commit()
                db.refresh(db_article)
            
            logger.info(f"Stored article: {article_id} - {article.get('title', '')[:50]}")
            
            # Store embedding in Pinecone
            self._store_embedding(article_id, article)
            
            return article_id
            
        except Exception as e:
            logger.error(f"Failed to store article: {e}")
            return None
    
    def _store_embedding(self, article_id: str, article: Dict[str, Any]):
        """
        Store article embedding in Pinecone
        
        Args:
            article_id: Article ID
            article: Article dictionary
        """
        if not self.pinecone._initialized:
            logger.warning("Pinecone not initialized, skipping embedding storage")
            return
        
        try:
            # Generate embedding
            embedding = self.embedding_service.generate_article_embedding(
                title=article.get("title", ""),
                content=article.get("content", "") or article.get("summary", ""),
                summary=article.get("summary")
            )
            
            if not embedding:
                logger.warning("Failed to generate embedding")
                return
            
            # Prepare metadata
            metadata = {
                "article_id": article_id,
                "title": article.get("title", "")[:500],  # Limit length
                "source": article.get("source", ""),
                "category": article.get("category", ""),
                "published_at": article.get("published_at").isoformat() if article.get("published_at") else None
            }
            
            # Store in Pinecone
            self.pinecone.upsert_article(
                article_id=article_id,
                vector=embedding,
                metadata=metadata
            )
            
            logger.debug(f"Stored embedding for article: {article_id}")
            
        except Exception as e:
            logger.error(f"Failed to store embedding: {e}")
    
    def process_and_store(
        self,
        category: Optional[str] = None,
        limit: int = 100,
        skip_duplicates: bool = True
    ) -> Dict[str, Any]:
        """
        Fetch, process, and store articles
        
        Args:
            category: Optional category filter
            limit: Maximum number of articles
            skip_duplicates: Skip duplicate articles
        
        Returns:
            Processing results dictionary
        """
        logger.info(f"Processing articles: category={category}, limit={limit}")
        
        # Fetch articles
        articles = self.fetch_articles(category=category, limit=limit)
        
        if not articles:
            logger.warning("No articles fetched")
            return {
                "fetched": 0,
                "stored": 0,
                "duplicates": 0,
                "errors": 0
            }
        
        results = {
            "fetched": len(articles),
            "stored": 0,
            "duplicates": 0,
            "errors": 0,
            "article_ids": []
        }
        
        # Process each article
        for article in articles:
            try:
                # Check for duplicates
                if skip_duplicates:
                    duplicate = self.check_duplicate(article)
                    if duplicate:
                        logger.debug(f"Duplicate found: {article.get('title', '')[:50]}")
                        results["duplicates"] += 1
                        continue
                
                # Store article
                article_id = self.store_article(article)
                if article_id:
                    results["stored"] += 1
                    results["article_ids"].append(article_id)
                else:
                    results["errors"] += 1
                    
            except Exception as e:
                logger.error(f"Error processing article: {e}")
                results["errors"] += 1
        
        logger.info(f"Processing complete: {results}")
        return results


# Global News Fetcher Agent instance
news_fetcher_agent = NewsFetcherAgent()

