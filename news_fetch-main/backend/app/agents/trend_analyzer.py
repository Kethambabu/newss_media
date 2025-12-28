"""
Trend Analyzer Agent
Analyzes trending topics from articles, calculates trend velocity, and identifies hot topics
"""

import re
import json
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta, timezone
from collections import defaultdict
from app.agents.base_agent import BaseAgent
from app.services.groq_client import groq_client
from app.services.prompt_templates import prompt_templates
# Lazy imports for services
embedding_service = None
pinecone_service = None
from app.utils.logger import get_logger
from app.database.models import SentimentEnum

logger = get_logger("trend_analyzer")


class TrendAnalyzerAgent(BaseAgent):
    """Agent for analyzing trending topics from articles"""
    
    # Time windows for trend calculation (in hours)
    TIME_WINDOW_SHORT = 1  # Last hour
    TIME_WINDOW_MEDIUM = 6  # Last 6 hours
    TIME_WINDOW_LONG = 24  # Last 24 hours
    
    # Hot topic thresholds
    HOT_TOPIC_VELOCITY_THRESHOLD = 0.5  # 50% increase rate
    HOT_TOPIC_MENTIONS_THRESHOLD = 5  # Minimum mentions
    
    # Pinecone namespace for topics
    PINECONE_NAMESPACE_TOPICS = "topics"
    
    def __init__(self):
        """Initialize Trend Analyzer Agent"""
        super().__init__(
            name="TrendAnalyzer",
            role="trend_analyzer",
            agent_type="analysis",
            max_retries=3
        )
        self.groq = groq_client
        self.topic_cache = {}  # Cache for topic clustering
    
    def initialize(self) -> bool:
        """
        Initialize the agent
        
        Returns:
            bool: True if successful
        """
        if not super().initialize():
            return False
        
        logger.info("Trend Analyzer Agent initialized successfully")
        return True
    
    def extract_topics(
        self,
        articles: List[Dict[str, Any]],
        max_topics: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Extract key topics from articles using AutoGen
        
        Args:
            articles: List of article dictionaries
            max_topics: Maximum number of topics to extract
        
        Returns:
            List of extracted topics with metadata
        """
        logger.info(f"Extracting topics from {len(articles)} articles")
        
        if not articles:
            logger.warning("No articles provided for topic extraction")
            return []
        
        # Prepare articles summary for LLM
        articles_summary = self._prepare_articles_summary(articles)
        
        # Use prompt template for trend analysis
        prompt = prompt_templates.trend_analysis(articles_summary)
        
        try:
            if not self._initialized:
                logger.warning("Agent not initialized, initializing now...")
                if not self.initialize():
                    logger.error("Failed to initialize agent, using fallback")
                    return self._fallback_topic_extraction(articles, max_topics)
            
            # Use AutoGen to process the topic extraction request
            response = self.process(prompt, context={"max_topics": max_topics})
            
            if not response:
                logger.warning("AutoGen returned no response, using fallback extraction")
                return self._fallback_topic_extraction(articles, max_topics)
            
            # Parse AutoGen response
            topics = self._parse_topic_response(response, articles, max_topics)
            
            logger.info(f"Extracted {len(topics)} topics")
            return topics
            
        except Exception as e:
            logger.error(f"AutoGen processing failed: {e}, using fallback")
            return self._fallback_topic_extraction(articles, max_topics)
    
    def calculate_trends(
        self,
        topics: List[Dict[str, Any]],
        time_window_hours: int = 24
    ) -> List[Dict[str, Any]]:
        """
        Calculate trend metrics for topics
        
        Args:
            topics: List of topic dictionaries
            time_window_hours: Time window for trend calculation
        
        Returns:
            List of topics with trend metrics
        """
        logger.info(f"Calculating trends for {len(topics)} topics over {time_window_hours} hours")
        
        try:
            from app.database.connection import get_db
            from app.database.models import Trend as TrendModel, Article as ArticleModel
            
            # Get time threshold
            time_threshold = datetime.now(timezone.utc) - timedelta(hours=time_window_hours)
            
            with get_db() as db:
                # Get recent articles - select only needed columns to avoid missing column errors
                try:
                    recent_articles = db.query(
                        ArticleModel.id,
                        ArticleModel.title,
                        ArticleModel.content,
                        ArticleModel.sentiment,
                        ArticleModel.created_at
                    ).filter(
                        ArticleModel.created_at >= time_threshold
                    ).all()
                except Exception as e:
                    # Fallback: try selecting all but handle missing columns
                    logger.warning(f"Column-specific query failed: {e}, trying full query")
                    try:
                        recent_articles = db.query(ArticleModel).filter(
                            ArticleModel.created_at >= time_threshold
                        ).all()
                    except Exception as e2:
                        logger.error(f"Article query failed: {e2}")
                        return []
                
                # Count mentions per topic
                topic_mentions = defaultdict(int)
                topic_sentiments = defaultdict(list)
                
                for article in recent_articles:
                    # Handle both tuple (from column query) and object (from full query)
                    if isinstance(article, tuple):
                        title = article[1] or ""
                        content = article[2] or ""
                        sentiment = article[3]
                    else:
                        title = article.title or ""
                        content = article.content or ""
                        sentiment = article.sentiment
                    
                    article_text = f"{title} {content}".lower()
                    
                    for topic in topics:
                        topic_name = topic.get("name", "").lower()
                        if topic_name and topic_name in article_text:
                            topic_mentions[topic_name] += 1
                            
                            # Collect sentiment
                            if sentiment:
                                sentiment_value = sentiment.value if hasattr(sentiment, 'value') else str(sentiment)
                                topic_sentiments[topic_name].append(sentiment_value)
                
                # Calculate trend metrics
                trends = []
                for topic in topics:
                    topic_name = topic.get("name", "")
                    topic_lower = topic_name.lower()
                    
                    mentions = topic_mentions.get(topic_lower, 0)
                    
                    # Get previous period mentions for velocity calculation
                    previous_threshold = datetime.now(timezone.utc) - timedelta(hours=time_window_hours * 2)
                    try:
                        previous_articles = db.query(
                            ArticleModel.id,
                            ArticleModel.title,
                            ArticleModel.content,
                            ArticleModel.created_at
                        ).filter(
                            ArticleModel.created_at >= previous_threshold,
                            ArticleModel.created_at < time_threshold
                        ).all()
                    except Exception as e:
                        logger.warning(f"Previous articles query failed: {e}")
                        previous_articles = []
                    
                    previous_mentions = 0
                    for article in previous_articles:
                        # Handle both tuple and object
                        if isinstance(article, tuple):
                            title = article[1] or ""
                            content = article[2] or ""
                        else:
                            title = article.title or ""
                            content = article.content or ""
                        article_text = f"{title} {content}".lower()
                        if topic_lower in article_text:
                            previous_mentions += 1
                    
                    # Calculate velocity (rate of increase)
                    if previous_mentions > 0:
                        velocity = (mentions - previous_mentions) / previous_mentions
                    elif mentions > 0:
                        velocity = 1.0  # New topic
                    else:
                        velocity = 0.0
                    
                    # Calculate sentiment
                    sentiments = topic_sentiments.get(topic_lower, [])
                    sentiment = self._calculate_topic_sentiment(sentiments)
                    
                    # Determine if hot topic
                    is_hot = (
                        mentions >= self.HOT_TOPIC_MENTIONS_THRESHOLD and
                        velocity >= self.HOT_TOPIC_VELOCITY_THRESHOLD
                    )
                    
                    # Calculate change percentage
                    change_percentage = velocity * 100 if velocity else 0.0
                    
                    trends.append({
                        "name": topic_name,
                        "mentions": mentions,
                        "previous_mentions": previous_mentions,
                        "velocity": velocity,
                        "change_percentage": change_percentage,
                        "sentiment": sentiment,
                        "is_hot": is_hot,
                        "time_window_hours": time_window_hours
                    })
                
                # Sort by mentions (descending)
                trends.sort(key=lambda x: x["mentions"], reverse=True)
                
                logger.info(f"Calculated trends for {len(trends)} topics")
                return trends
                
        except Exception as e:
            logger.error(f"Error calculating trends: {e}")
            return []
    
    def cluster_topics(
        self,
        topics: List[Dict[str, Any]],
        similarity_threshold: float = 0.8
    ) -> List[Dict[str, Any]]:
        """
        Cluster similar topics using Pinecone
        
        Args:
            topics: List of topic dictionaries
            similarity_threshold: Similarity threshold for clustering
        
        Returns:
            Clustered topics
        """
        logger.info(f"Clustering {len(topics)} topics using Pinecone")
        
        # Lazy import
        global pinecone_service, embedding_service
        if pinecone_service is None:
            from app.services import pinecone_service as ps, embedding_service as es
            pinecone_service = ps
            embedding_service = es
        
        if not pinecone_service._initialized:
            logger.warning("Pinecone not initialized, skipping clustering")
            return topics
        
        try:
            clustered = []
            processed_topics = set()
            
            for topic in topics:
                topic_name = topic.get("name", "")
                
                if topic_name in processed_topics:
                    continue
                
                # Generate embedding for topic
                embedding = embedding_service.generate_embedding(topic_name)
                
                if not embedding:
                    # If embedding fails, add topic as-is
                    clustered.append(topic)
                    processed_topics.add(topic_name)
                    continue
                
                # Search for similar topics in Pinecone
                try:
                    results = pinecone_service.index.query(
                        vector=embedding,
                        top_k=10,
                        namespace=self.PINECONE_NAMESPACE_TOPICS,
                        include_metadata=True
                    )
                    
                    # Find similar topics
                    similar_topics = []
                    for match in results.matches:
                        if match.score >= similarity_threshold:
                            similar_topics.append({
                                "name": match.metadata.get("name", ""),
                                "similarity": match.score
                            })
                    
                    # If similar topics found, merge them
                    if similar_topics:
                        # Use the most mentioned topic as cluster representative
                        cluster_representative = topic
                        cluster_mentions = topic.get("mentions", 0)
                        
                        for similar in similar_topics:
                            similar_name = similar["name"]
                            if similar_name in processed_topics:
                                continue
                            
                            # Find original topic
                            for t in topics:
                                if t.get("name", "").lower() == similar_name.lower():
                                    if t.get("mentions", 0) > cluster_mentions:
                                        cluster_representative = t
                                        cluster_mentions = t.get("mentions", 0)
                                    processed_topics.add(similar_name)
                                    break
                        
                        clustered.append(cluster_representative)
                    else:
                        # New topic, store in Pinecone
                        self._store_topic_in_pinecone(topic_name, embedding)
                        clustered.append(topic)
                        processed_topics.add(topic_name)
                        
                except Exception as e:
                    logger.warning(f"Pinecone query failed: {e}, adding topic as-is")
                    clustered.append(topic)
                    processed_topics.add(topic_name)
            
            logger.info(f"Clustered into {len(clustered)} unique topics")
            return clustered
            
        except Exception as e:
            logger.error(f"Error clustering topics: {e}")
            return topics
    
    def analyze_trends(
        self,
        articles: List[Dict[str, Any]],
        time_window_hours: int = 24,
        max_topics: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Complete trend analysis: extract topics, calculate trends, cluster, and calculate sentiment
        
        Args:
            articles: List of article dictionaries
            time_window_hours: Time window for trend calculation
            max_topics: Maximum number of topics to extract
        
        Returns:
            List of trending topics with all metrics
        """
        logger.info(f"Analyzing trends from {len(articles)} articles")
        
        # Step 1: Extract topics
        topics = self.extract_topics(articles, max_topics)
        
        if not topics:
            logger.warning("No topics extracted")
            return []
        
        # Step 2: Calculate trends
        trends = self.calculate_trends(topics, time_window_hours)
        
        # Step 3: Cluster similar topics
        clustered_trends = self.cluster_topics(trends)
        
        # Step 4: Update database
        self._update_trends_database(clustered_trends)
        
        return clustered_trends
    
    def _prepare_articles_summary(self, articles: List[Dict[str, Any]]) -> str:
        """Prepare articles summary for LLM analysis"""
        summary_parts = []
        
        for i, article in enumerate(articles[:50], 1):  # Limit to 50 articles
            title = article.get("title", "")
            content = article.get("content", "") or article.get("summary", "")
            category = article.get("category", "")
            
            summary_parts.append(
                f"Article {i}:\n"
                f"Title: {title}\n"
                f"Category: {category}\n"
                f"Content: {content[:200]}...\n"
            )
        
        return "\n".join(summary_parts)
    
    def _parse_topic_response(
        self,
        response: str,
        articles: List[Dict[str, Any]],
        max_topics: int
    ) -> List[Dict[str, Any]]:
        """Parse AutoGen response for topics"""
        topics = []
        
        try:
            # Try to extract topics from response
            # Format: "1. [topic name] - Mentions: [count] - Sentiment: [sentiment] - Trend: [direction]"
            lines = response.split("\n")
            
            for line in lines:
                # Match topic pattern
                match = re.search(
                    r'(\d+)\.\s*([^-]+?)\s*-\s*Mentions:\s*(\d+)\s*-\s*Sentiment:\s*(\w+)\s*-\s*Trend:\s*(\w+)',
                    line,
                    re.IGNORECASE
                )
                
                if match:
                    topic_name = match.group(2).strip()
                    mentions = int(match.group(3))
                    sentiment = match.group(4).lower()
                    trend_direction = match.group(5).lower()
                    
                    topics.append({
                        "name": topic_name,
                        "mentions": mentions,
                        "sentiment": sentiment,
                        "trend_direction": trend_direction
                    })
            
            # If parsing failed, use fallback
            if not topics:
                return self._fallback_topic_extraction(articles, max_topics)
            
            return topics[:max_topics]
            
        except Exception as e:
            logger.error(f"Error parsing topic response: {e}")
            return self._fallback_topic_extraction(articles, max_topics)
    
    def _fallback_topic_extraction(
        self,
        articles: List[Dict[str, Any]],
        max_topics: int
    ) -> List[Dict[str, Any]]:
        """Fallback topic extraction using keyword frequency"""
        logger.info("Using fallback topic extraction")
        
        # Simple keyword-based extraction
        word_freq = defaultdict(int)
        
        for article in articles:
            title = article.get("title", "")
            content = article.get("content", "") or article.get("summary", "")
            text = f"{title} {content}".lower()
            
            # Extract words (simple approach)
            words = re.findall(r'\b[a-z]{4,}\b', text)
            
            # Filter common words
            stop_words = {
                "this", "that", "with", "from", "have", "been", "will", "would",
                "could", "should", "about", "their", "there", "these", "those"
            }
            
            for word in words:
                if word not in stop_words and len(word) > 3:
                    word_freq[word] += 1
        
        # Get top topics
        top_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:max_topics]
        
        topics = []
        for word, count in top_words:
            topics.append({
                "name": word.title(),
                "mentions": count,
                "sentiment": "neutral",
                "trend_direction": "stable"
            })
        
        return topics
    
    def _calculate_topic_sentiment(self, sentiments: List[str]) -> str:
        """Calculate overall sentiment for a topic"""
        if not sentiments:
            return "neutral"
        
        sentiment_counts = defaultdict(int)
        for sent in sentiments:
            sentiment_counts[sent] += 1
        
        # Return most common sentiment
        most_common = max(sentiment_counts.items(), key=lambda x: x[1])
        return most_common[0]
    
    def _store_topic_in_pinecone(self, topic_name: str, embedding: List[float]):
        """Store topic embedding in Pinecone"""
        try:
            # Lazy import
            global pinecone_service
            if pinecone_service is None:
                from app.services import pinecone_service as ps
                pinecone_service = ps
            
            if not pinecone_service._initialized:
                return
            
            # Generate topic ID
            import hashlib
            topic_id = hashlib.md5(topic_name.encode()).hexdigest()
            
            # Upsert to Pinecone
            pinecone_service.index.upsert(
                vectors=[{
                    "id": topic_id,
                    "values": embedding,
                    "metadata": {
                        "name": topic_name,
                        "type": "topic",
                        "created_at": datetime.now(timezone.utc).isoformat()
                    }
                }],
                namespace=self.PINECONE_NAMESPACE_TOPICS
            )
            
            logger.debug(f"Stored topic '{topic_name}' in Pinecone")
            
        except Exception as e:
            logger.warning(f"Failed to store topic in Pinecone: {e}")
    
    def _update_trends_database(self, trends: List[Dict[str, Any]]):
        """Update trends in MySQL database"""
        try:
            from app.database.connection import get_db
            from app.database.models import Trend as TrendModel
            from app.utils.helpers import generate_uuid
            
            with get_db() as db:
                for trend in trends:
                    topic_name = trend.get("name", "")
                    if not topic_name:
                        continue
                    
                    # Check if trend exists
                    # Query without loading enum fields to avoid enum mapping issues
                    try:
                        existing_trend = db.query(TrendModel).filter(
                            TrendModel.topic == topic_name
                        ).first()
                    except Exception as query_error:
                        # If query fails due to enum issues, try to handle it
                        logger.warning(f"Query failed for topic {topic_name}, treating as new: {query_error}")
                        existing_trend = None
                    
                    # Convert sentiment to enum
                    sentiment_str = trend.get("sentiment", "neutral")
                    try:
                        # SentimentEnum values are lowercase ("positive", "neutral", "negative")
                        # But enum names are uppercase (POSITIVE, NEUTRAL, NEGATIVE)
                        # The trend dict contains lowercase values, so we need to map them
                        sentiment_lower = (sentiment_str or "neutral").lower()
                        if sentiment_lower == "positive":
                            sentiment_enum = SentimentEnum.POSITIVE
                        elif sentiment_lower == "negative":
                            sentiment_enum = SentimentEnum.NEGATIVE
                        else:
                            sentiment_enum = SentimentEnum.NEUTRAL
                    except (KeyError, AttributeError, TypeError):
                        sentiment_enum = SentimentEnum.NEUTRAL
                    
                    if existing_trend:
                        # Update existing trend
                        existing_trend.mentions = trend.get("mentions", 0)
                        existing_trend.change_percentage = trend.get("change_percentage", 0.0)
                        existing_trend.sentiment = sentiment_enum
                        existing_trend.is_hot = trend.get("is_hot", False)
                        existing_trend.updated_at = datetime.now(timezone.utc)
                    else:
                        # Create new trend
                        new_trend = TrendModel(
                            id=generate_uuid(),
                            topic=topic_name,
                            mentions=trend.get("mentions", 0),
                            change_percentage=trend.get("change_percentage", 0.0),
                            sentiment=sentiment_enum,
                            is_hot=trend.get("is_hot", False)
                        )
                        db.add(new_trend)
                    
                db.commit()
                
                logger.info(f"Updated {len(trends)} trends in database")
                
        except Exception as e:
            logger.error(f"Error updating trends database: {e}", exc_info=True)


# Global instance
trend_analyzer_agent = TrendAnalyzerAgent()

