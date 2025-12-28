"""
Article Processing Pipeline
Complete workflow for processing news articles through all analysis agents

Phase 4.2: Article Processing Pipeline Implementation

Workflow:
1. Fetch article (or receive from scheduler)
2. Check for duplicates (Pinecone)
3. Generate embedding and store in Pinecone
4. Process through all agents in parallel:
   - Credibility Analyzer
   - Sentiment Analyzer
   - Category Classifier
   - Breaking News Detector
5. Aggregate results
6. Store in MySQL
7. Update trends
8. Push to frontend (WebSocket)
"""

import asyncio
import json
from typing import Dict, Any, Optional, List, Callable
from datetime import datetime, timezone
from enum import Enum
from app.utils.logger import get_logger
from app.utils.helpers import generate_uuid

logger = get_logger("article_processor")


class ProcessingStage(str, Enum):
    """Processing stage enumeration"""
    FETCHED = "fetched"
    DUPLICATE_CHECKED = "duplicate_checked"
    EMBEDDING_GENERATED = "embedding_generated"
    EMBEDDING_STORED = "embedding_stored"
    AGENTS_PROCESSING = "agents_processing"
    RESULTS_AGGREGATED = "results_aggregated"
    STORED_IN_DB = "stored_in_db"
    TRENDS_UPDATED = "trends_updated"
    WEBSOCKET_NOTIFIED = "websocket_notified"
    COMPLETED = "completed"
    FAILED = "failed"


class ProcessingStatus:
    """Status tracking for article processing"""
    
    def __init__(self, article_id: str):
        self.article_id = article_id
        self.current_stage = ProcessingStage.FETCHED
        self.stages_completed = []
        self.errors = []
        self.start_time = datetime.now(timezone.utc)
        self.end_time = None
        self.progress_percentage = 0
        self.agent_results = {}
        self.final_result = None
    
    def update_stage(self, stage: ProcessingStage, error: Optional[str] = None):
        """Update processing stage"""
        self.current_stage = stage
        if stage not in self.stages_completed:
            self.stages_completed.append(stage)
        
        if error:
            self.errors.append(f"{stage.value}: {error}")
        
        # Calculate progress (10 stages total)
        total_stages = len(ProcessingStage)
        completed = len(self.stages_completed)
        self.progress_percentage = int((completed / total_stages) * 100)
    
    def is_complete(self) -> bool:
        """Check if processing is complete"""
        return self.current_stage in [ProcessingStage.COMPLETED, ProcessingStage.FAILED]
    
    def get_status_dict(self) -> Dict[str, Any]:
        """Get status as dictionary"""
        duration = None
        if self.end_time:
            duration = (self.end_time - self.start_time).total_seconds()
        elif self.current_stage != ProcessingStage.FAILED:
            duration = (datetime.now(timezone.utc) - self.start_time).total_seconds()
        
        return {
            "article_id": self.article_id,
            "current_stage": self.current_stage.value,
            "stages_completed": [s.value for s in self.stages_completed],
            "progress_percentage": self.progress_percentage,
            "errors": self.errors,
            "duration_seconds": duration,
            "agent_results": self.agent_results,
            "success": self.current_stage == ProcessingStage.COMPLETED
        }


class ArticleProcessor:
    """
    Article Processing Pipeline
    
    Processes articles through the complete workflow:
    1. Duplicate check
    2. Embedding generation and storage
    3. Parallel agent processing
    4. Result aggregation
    5. Database storage
    6. Trend updates
    7. WebSocket notifications
    """
    
    def __init__(self):
        """Initialize article processor"""
        self.processing_statuses: Dict[str, ProcessingStatus] = {}
        self.max_retries = 3
        self.retry_delay = 2  # seconds
    
    async def process_article(
        self,
        article: Dict[str, Any],
        article_id: Optional[str] = None,
        skip_duplicate_check: bool = False,
        skip_websocket: bool = False,
        progress_callback: Optional[Callable[[ProcessingStatus], None]] = None,
        max_retries: int = 3
    ) -> Dict[str, Any]:
        """
        Process a single article through the complete pipeline
        
        Args:
            article: Article dictionary with title, content, source, etc.
            article_id: Optional article ID (generated if not provided)
            skip_duplicate_check: Skip duplicate check (for testing)
            skip_websocket: Skip WebSocket notification (for testing)
            progress_callback: Optional callback for progress updates
        
        Returns:
            Processing result dictionary
        """
        # Generate article ID if not provided
        if not article_id:
            article_id = article.get("id") or generate_uuid()
            article["id"] = article_id
        
        # Initialize status tracking
        status = ProcessingStatus(article_id)
        self.processing_statuses[article_id] = status
        
        logger.info(f"Starting article processing pipeline: {article_id}")
        logger.info(f"Article: {article.get('title', 'Unknown')[:50]}...")
        
        # Process article (with retry logic built into individual steps)
        try:
            result = await self._process_article_internal(
                article, article_id, skip_duplicate_check, skip_websocket, status, progress_callback, max_retries
            )
            return result
        except Exception as e:
            logger.error(f"Article processing failed: {article_id} - {e}")
            status.update_stage(ProcessingStage.FAILED, str(e))
            status.end_time = datetime.now(timezone.utc)
            
            if progress_callback:
                progress_callback(status)
            
            return {
                "success": False,
                "article_id": article_id,
                "error": str(e),
                "status": status.get_status_dict()
            }
    
    async def _process_article_internal(
        self,
        article: Dict[str, Any],
        article_id: str,
        skip_duplicate_check: bool,
        skip_websocket: bool,
        status: ProcessingStatus,
        progress_callback: Optional[Callable[[ProcessingStatus], None]],
        max_retries: int = 3
    ) -> Dict[str, Any]:
        """Internal processing method with retry logic for critical steps"""
        # Initialize agent_results to avoid UnboundLocalError
        agent_results = {}
        
        # Step 1: Check for duplicates (Pinecone)
        if not skip_duplicate_check:
            status.update_stage(ProcessingStage.DUPLICATE_CHECKED)
            if progress_callback:
                progress_callback(status)
            
            duplicate = await self._check_duplicate(article)
            if duplicate:
                logger.info(f"Duplicate detected: {article_id} (similarity: {duplicate.get('score', 0):.2f})")
                status.update_stage(ProcessingStage.FAILED, "Duplicate article")
                status.end_time = datetime.now(timezone.utc)
                return {
                    "success": False,
                    "article_id": article_id,
                    "reason": "duplicate",
                    "duplicate_info": duplicate,
                    "status": status.get_status_dict()
                }
        
        # Step 2: Generate embedding
        status.update_stage(ProcessingStage.EMBEDDING_GENERATED)
        if progress_callback:
            progress_callback(status)
        
        embedding = await self._generate_embedding(article)
        if not embedding:
            logger.warning(f"Failed to generate embedding for {article_id}, continuing anyway...")
        else:
            # Step 3: Store embedding in Pinecone (only if embedding was generated)
            status.update_stage(ProcessingStage.EMBEDDING_STORED)
            if progress_callback:
                progress_callback(status)
            
            await self._store_embedding(article_id, article, embedding)
        
        # Step 4: Process through agents in parallel
        status.update_stage(ProcessingStage.AGENTS_PROCESSING)
        if progress_callback:
            progress_callback(status)
        
        try:
            agent_results = await self._process_with_agents(article, status, max_retries)
            status.agent_results = agent_results
            
            # Log what we got from agents
            if agent_results:
                logger.info(f"Agent results for {article_id}: keys={list(agent_results.keys())}")
                if "credibility" in agent_results or "credibility_analysis" in agent_results:
                    cred = agent_results.get("credibility") or agent_results.get("credibility_analysis")
                    logger.info(f"Credibility result type: {type(cred)}, value: {cred}")
                if "sentiment" in agent_results or "sentiment_analysis" in agent_results:
                    sent = agent_results.get("sentiment") or agent_results.get("sentiment_analysis")
                    logger.info(f"Sentiment result type: {type(sent)}, value: {sent}")
        except Exception as e:
            logger.error(f"Agent processing failed for {article_id}: {e}", exc_info=True)
            # Use empty results if agent processing fails
            agent_results = {"success": False, "error": str(e)}
            status.agent_results = agent_results
        
        # Step 5: Aggregate results
        status.update_stage(ProcessingStage.RESULTS_AGGREGATED)
        if progress_callback:
            progress_callback(status)
        
        aggregated_results = self._aggregate_results(agent_results, article)
        status.final_result = aggregated_results
        
        # Log aggregated results
        logger.info(f"Aggregated results for {article_id}: credibility={aggregated_results.get('credibility')}, sentiment={aggregated_results.get('sentiment')}")
        
        # Step 6: Store in MySQL database
        status.update_stage(ProcessingStage.STORED_IN_DB)
        if progress_callback:
            progress_callback(status)
        
        db_article_id = await self._store_in_database(article, aggregated_results, article_id)
        if not db_article_id:
            raise Exception("Failed to store article in database")
        
        # Step 7: Update trends
        status.update_stage(ProcessingStage.TRENDS_UPDATED)
        if progress_callback:
            progress_callback(status)
        
        await self._update_trends(article, aggregated_results)
        
        # Step 8: Push to frontend via WebSocket
        if not skip_websocket:
            status.update_stage(ProcessingStage.WEBSOCKET_NOTIFIED)
            if progress_callback:
                progress_callback(status)
            
            await self._notify_frontend(db_article_id, article, aggregated_results)
        
        # Mark as completed
        status.update_stage(ProcessingStage.COMPLETED)
        status.end_time = datetime.now(timezone.utc)
        
        if progress_callback:
            progress_callback(status)
        
        logger.info(f"✅ Article processing completed: {article_id}")
        
        return {
            "success": True,
            "article_id": db_article_id,
            "results": aggregated_results,
            "status": status.get_status_dict()
        }
    
    async def _check_duplicate(self, article: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Check for duplicate article using Pinecone
        
        Args:
            article: Article dictionary
        
        Returns:
            Duplicate article info if found, None otherwise
        """
        try:
            from app.agents import news_fetcher_agent
            
            # Use news fetcher agent's duplicate check
            duplicate = news_fetcher_agent.check_duplicate(article)
            return duplicate
            
        except Exception as e:
            logger.error(f"Error checking duplicate: {e}")
            return None
    
    async def _generate_embedding(self, article: Dict[str, Any]) -> Optional[List[float]]:
        """
        Generate embedding for article
        
        Args:
            article: Article dictionary
        
        Returns:
            Embedding vector or None if failed
        """
        try:
            from app.services.embedding_service import embedding_service
            
            embedding = embedding_service.generate_article_embedding(
                title=article.get("title", ""),
                content=article.get("content", "") or article.get("summary", ""),
                summary=article.get("summary")
            )
            
            return embedding
            
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            return None
    
    async def _store_embedding(
        self,
        article_id: str,
        article: Dict[str, Any],
        embedding: List[float]
    ):
        """
        Store embedding in Pinecone
        
        Args:
            article_id: Article ID
            article: Article dictionary
            embedding: Embedding vector
        """
        try:
            from app.services.pinecone_service import pinecone_service
            
            if not pinecone_service._initialized:
                logger.warning("Pinecone not initialized, skipping embedding storage")
                return
            
            # Prepare metadata
            metadata = {
                "article_id": article_id,
                "title": article.get("title", "")[:500],
                "source": article.get("source", ""),
                "category": article.get("category", ""),
                "published_at": article.get("published_at").isoformat() if article.get("published_at") and hasattr(article.get("published_at"), "isoformat") else str(article.get("published_at", ""))
            }
            
            # Store in Pinecone
            success = pinecone_service.upsert_article(
                article_id=article_id,
                vector=embedding,
                metadata=metadata
            )
            
            if success:
                logger.debug(f"Stored embedding for article: {article_id}")
            else:
                logger.warning(f"Failed to store embedding for article: {article_id}")
            
        except Exception as e:
            logger.error(f"Error storing embedding: {e}")
    
    async def _process_with_agents(
        self,
        article: Dict[str, Any],
        status: ProcessingStatus,
        max_retries: int = 3
    ) -> Dict[str, Any]:
        """
        Process article through all agents in parallel (with retry logic)
        
        Args:
            article: Article dictionary
            status: Processing status tracker
            max_retries: Maximum retry attempts
        
        Returns:
            Dictionary of agent results
        """
        from app.agents import coordinator
        
        # Convert datetime to string for JSON serialization
        article_for_processing = article.copy()
        if article_for_processing.get("published_at") and isinstance(article_for_processing["published_at"], datetime):
            article_for_processing["published_at"] = article_for_processing["published_at"].isoformat()
        
        # Retry logic for agent processing
        last_error = None
        for attempt in range(max_retries):
            try:
                # Use coordinator to process article (already handles parallel processing)
                processing_result = coordinator.process_new_article(
                    article=article_for_processing,
                    use_cache=False
                )
                
                if processing_result.get("success"):
                    return processing_result
                else:
                    # If not successful but no exception, log and retry
                    if attempt < max_retries - 1:
                        wait_time = self.retry_delay * (2 ** attempt)
                        logger.warning(f"Agent processing attempt {attempt + 1} returned unsuccessful, retrying in {wait_time}s")
                        await asyncio.sleep(wait_time)
                    else:
                        logger.error(f"Agent processing failed after {max_retries} attempts")
                        return processing_result  # Return even if unsuccessful
                        
            except Exception as e:
                last_error = e
                if attempt < max_retries - 1:
                    wait_time = self.retry_delay * (2 ** attempt)
                    logger.warning(f"Agent processing attempt {attempt + 1} failed, retrying in {wait_time}s: {e}")
                    await asyncio.sleep(wait_time)
                else:
                    logger.error(f"Agent processing failed after {max_retries} attempts: {e}")
                    raise
        
        # Should never reach here
        raise last_error or Exception("Agent processing failed")
    
    def _aggregate_results(
        self,
        agent_results: Dict[str, Any],
        article: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Aggregate results from all agents
        
        Args:
            agent_results: Results from coordinator
            article: Original article
        
        Returns:
            Aggregated results dictionary
        """
        # Extract individual agent results from coordinator output
        # Coordinator returns: credibility_analysis, sentiment_analysis, category_classification, etc.
        # We need to extract the actual values from these nested results
        
        # Extract credibility - coordinator returns it as "credibility_analysis"
        credibility_result = agent_results.get("credibility") or agent_results.get("credibility_analysis")
        
        # Extract sentiment - coordinator returns it as "sentiment_analysis"
        sentiment_result = agent_results.get("sentiment") or agent_results.get("sentiment_analysis")
        
        # Extract category - coordinator returns it as "category_classification"
        category_result = agent_results.get("category") or agent_results.get("category_classification")
        
        # Extract breaking news - coordinator returns it as "breaking_news_detection"
        breaking_news_result = agent_results.get("breaking_news") or agent_results.get("breaking_news_detection")
        
        # Extract trends - coordinator returns it as "trend_analysis"
        trends_result = agent_results.get("trends") or agent_results.get("trend_analysis")
        
        aggregated = {
            "article_id": article.get("id"),
            "title": article.get("title"),
            "source": article.get("source"),
            "credibility": credibility_result,
            "sentiment": sentiment_result,
            "category": category_result,
            "breaking_news": breaking_news_result,
            "trends": trends_result,
            "source_verification": agent_results.get("source_verification"),
            "success": agent_results.get("success", False),
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        
        logger.debug(f"Aggregated results for {article.get('id')}: credibility={credibility_result}, sentiment={sentiment_result}")
        
        return aggregated
    
    async def _store_in_database(
        self,
        article: Dict[str, Any],
        results: Dict[str, Any],
        article_id: str
    ) -> Optional[str]:
        """
        Store article and analysis results in MySQL database
        
        Args:
            article: Article dictionary
            results: Aggregated analysis results
            article_id: Article ID
        
        Returns:
            Article ID if successful, None otherwise
        """
        try:
            from app.database.connection import get_db
            from app.database.models import (
                Article as ArticleModel,
                SentimentEnum,
                BreakingNewsPriorityEnum
            )
            
            with get_db() as db:
                # Check if article already exists
                existing = db.query(ArticleModel).filter(ArticleModel.id == article_id).first()
                
                if existing:
                    # Update existing article with analysis results
                    db_article = existing
                else:
                    # Create new article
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
                    db.add(db_article)
                
                # Update with analysis results
                # Credibility result is a dict with "score" key
                credibility = results.get("credibility")
                if credibility:
                    if isinstance(credibility, dict):
                        score = credibility.get("score")
                        if score is not None:
                            db_article.credibility_score = int(score)
                            logger.info(f"✅ Updated credibility_score for {article_id}: {score}")
                        else:
                            logger.warning(f"Credibility dict has no 'score' key: {credibility}")
                    elif isinstance(credibility, (int, float)):
                        db_article.credibility_score = int(credibility)
                        logger.info(f"✅ Updated credibility_score for {article_id}: {credibility}")
                else:
                    logger.warning(f"No credibility result found for {article_id}")
                
                # Sentiment result is a dict with "sentiment" key
                sentiment = results.get("sentiment")
                if sentiment:
                    if isinstance(sentiment, dict):
                        sentiment_str = sentiment.get("sentiment", "neutral")
                        if sentiment_str in ["positive", "neutral", "negative"]:
                            db_article.sentiment = SentimentEnum(sentiment_str)
                            logger.info(f"✅ Updated sentiment for {article_id}: {sentiment_str}")
                        else:
                            logger.warning(f"Invalid sentiment value: {sentiment_str}")
                    elif isinstance(sentiment, str):
                        sentiment_str = sentiment.lower()
                        if sentiment_str in ["positive", "neutral", "negative"]:
                            db_article.sentiment = SentimentEnum(sentiment_str)
                            logger.info(f"✅ Updated sentiment for {article_id}: {sentiment_str}")
                else:
                    logger.warning(f"No sentiment result found for {article_id}")
                
                category = results.get("category")
                if category:
                    if isinstance(category, dict):
                        category_str = category.get("category") or category.get("primary_category")
                    else:
                        category_str = str(category)
                    if category_str:
                        db_article.category = category_str
                
                breaking_news = results.get("breaking_news")
                if breaking_news:
                    if isinstance(breaking_news, dict):
                        is_breaking = breaking_news.get("is_breaking", False)
                        priority = breaking_news.get("priority")
                    else:
                        is_breaking = bool(breaking_news)
                        priority = None
                    
                    db_article.is_breaking = is_breaking
                    if priority and priority in ["critical", "high", "medium"]:
                        db_article.breaking_news_priority = BreakingNewsPriorityEnum(priority)
                
                trends = results.get("trends")
                if trends:
                    if isinstance(trends, dict):
                        is_trending = trends.get("is_trending", False)
                    else:
                        is_trending = bool(trends)
                    db_article.is_trending = is_trending
                
                db.commit()
                db.refresh(db_article)
                
                logger.debug(f"Stored article in database: {article_id}")
                return article_id
                
        except Exception as e:
            logger.error(f"Error storing article in database: {e}")
            return None
    
    async def _update_trends(
        self,
        article: Dict[str, Any],
        results: Dict[str, Any]
    ):
        """
        Update trends table with article information
        
        Args:
            article: Article dictionary
            results: Analysis results
        """
        try:
            from app.agents import trend_analyzer_agent
            
            # Update trends using trend analyzer agent
            # This is done asynchronously and doesn't block
            # The trend analyzer will update the trends table
            logger.debug(f"Trends will be updated by trend analyzer agent")
            
        except Exception as e:
            logger.warning(f"Error updating trends: {e}")
            # Don't fail the entire pipeline if trends update fails
    
    async def _notify_frontend(
        self,
        article_id: str,
        article: Dict[str, Any],
        results: Dict[str, Any]
    ):
        """
        Send WebSocket notification to frontend
        
        Args:
            article_id: Article ID
            article: Article dictionary
            results: Analysis results
        """
        try:
            from app.services.websocket_manager import (
                broadcast_new_article,
                broadcast_breaking_news
            )
            
            # Prepare article data for frontend
            article_data = {
                "id": article_id,
                "title": article.get("title", ""),
                "source": article.get("source", ""),
                "category": results.get("category") or article.get("category", ""),
                "summary": article.get("summary", ""),
                "image_url": article.get("image_url"),
                "article_url": article.get("article_url"),
                "credibility_score": results.get("credibility", {}).get("score") if isinstance(results.get("credibility"), dict) else None,
                "sentiment": results.get("sentiment", {}).get("sentiment") if isinstance(results.get("sentiment"), dict) else results.get("sentiment"),
                "is_breaking": results.get("breaking_news", {}).get("is_breaking", False) if isinstance(results.get("breaking_news"), dict) else False,
                "is_trending": results.get("trends", {}).get("is_trending", False) if isinstance(results.get("trends"), dict) else False
            }
            
            # Broadcast new article
            await broadcast_new_article(article_data)
            
            # If breaking news, also send breaking news alert
            breaking_news = results.get("breaking_news", {})
            if isinstance(breaking_news, dict) and breaking_news.get("is_breaking", False):
                priority = breaking_news.get("priority", "medium")
                await broadcast_breaking_news(article_data, priority=priority)
            
            logger.debug(f"Sent WebSocket notification for article: {article_id}")
            
        except Exception as e:
            logger.warning(f"Error sending WebSocket notification: {e}")
            # Don't fail the entire pipeline if WebSocket fails
    
    async def process_batch(
        self,
        articles: List[Dict[str, Any]],
        max_concurrent: int = 5,
        progress_callback: Optional[Callable[[ProcessingStatus], None]] = None
    ) -> Dict[str, Any]:
        """
        Process multiple articles in batch with concurrency control
        
        Args:
            articles: List of article dictionaries
            max_concurrent: Maximum concurrent processing tasks
            progress_callback: Optional callback for progress updates
        
        Returns:
            Batch processing results
        """
        logger.info(f"Processing batch of {len(articles)} articles (max concurrent: {max_concurrent})")
        
        results = []
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def process_with_semaphore(article):
            async with semaphore:
                return await self.process_article(
                    article=article,
                    progress_callback=progress_callback
                )
        
        # Process all articles with concurrency control
        tasks = [process_with_semaphore(article) for article in articles]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Process results
        successful = []
        failed = []
        duplicates = []
        
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                failed.append({
                    "article": articles[i].get("title", "Unknown"),
                    "error": str(result)
                })
            elif result.get("success"):
                successful.append(result)
            elif result.get("reason") == "duplicate":
                duplicates.append(result)
            else:
                failed.append(result)
        
        logger.info(f"Batch processing complete: {len(successful)} successful, {len(failed)} failed, {len(duplicates)} duplicates")
        
        return {
            "total": len(articles),
            "successful": len(successful),
            "failed": len(failed),
            "duplicates": len(duplicates),
            "results": results,
            "successful_articles": successful,
            "failed_articles": failed,
            "duplicate_articles": duplicates
        }
    
    def get_processing_status(self, article_id: str) -> Optional[Dict[str, Any]]:
        """
        Get processing status for an article
        
        Args:
            article_id: Article ID
        
        Returns:
            Status dictionary or None if not found
        """
        if article_id in self.processing_statuses:
            return self.processing_statuses[article_id].get_status_dict()
        return None
    
    def get_all_statuses(self) -> Dict[str, Dict[str, Any]]:
        """Get all processing statuses"""
        return {
            article_id: status.get_status_dict()
            for article_id, status in self.processing_statuses.items()
        }


# Global article processor instance
article_processor = ArticleProcessor()

