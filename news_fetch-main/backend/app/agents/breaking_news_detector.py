"""
Breaking News Detector Agent
Detects breaking news articles and assigns priority levels based on recency, urgency, and impact
"""

import re
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from app.agents.base_agent import BaseAgent
from app.services.groq_client import groq_client
from app.services.prompt_templates import prompt_templates
from app.utils.logger import get_logger
from app.database.models import BreakingNewsPriorityEnum

logger = get_logger("breaking_news_detector")


class BreakingNewsDetectorAgent(BaseAgent):
    """Agent for detecting breaking news and assigning priority levels"""
    
    # Priority categories
    CRITICAL_CATEGORIES = ["Politics", "Government", "Disasters", "Health", "Security"]
    HIGH_CATEGORIES = ["Business", "Technology", "Finance", "Health", "Science"]
    MEDIUM_CATEGORIES = ["Sports", "Entertainment", "Education", "Other"]
    
    # Urgency keywords
    URGENCY_KEYWORDS = [
        "breaking", "urgent", "alert", "emergency", "crisis", "disaster",
        "attack", "accident", "outbreak", "announcement", "decision",
        "developing", "live", "just in", "latest", "update"
    ]
    
    # High-authority sources (can be expanded)
    HIGH_AUTHORITY_SOURCES = [
        "reuters", "ap", "associated press", "bbc", "cnn", "the new york times",
        "the washington post", "the guardian", "bloomberg", "wall street journal"
    ]
    
    def __init__(self):
        """Initialize Breaking News Detector Agent"""
        super().__init__(
            name="BreakingNewsDetector",
            role="breaking_news_detector",
            agent_type="detection",
            max_retries=3
        )
        self.groq = groq_client
    
    def initialize(self) -> bool:
        """
        Initialize the agent
        
        Returns:
            bool: True if successful
        """
        if not super().initialize():
            return False
        
        logger.info("Breaking News Detector Agent initialized successfully")
        return True
    
    def detect_breaking_news(
        self,
        article: Dict[str, Any],
        article_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Detect if article is breaking news and assign priority
        
        Args:
            article: Article dictionary with title, content, published_at, source, etc.
            article_id: Optional article ID if already stored
        
        Returns:
            Breaking news detection result with is_breaking, priority, and reasoning
        """
        logger.info(f"Detecting breaking news for article: {article.get('title', '')[:50]}...")
        
        title = article.get("title", "")
        content = article.get("content", "") or article.get("summary", "")
        source = article.get("source", "")
        published_at = article.get("published_at")
        category = article.get("category", "")
        
        if not title and not content:
            logger.warning("No content provided for breaking news detection")
            return {
                "is_breaking": False,
                "priority": None,
                "reasoning": "No content available for analysis"
            }
        
        # Step 1: Recency check (within last 30 minutes)
        recency_score = self._check_recency(published_at)
        
        # Step 2: Source authority check
        source_score = self._check_source_authority(source)
        
        # Step 3: Content urgency indicators
        urgency_score = self._check_urgency_indicators(title, content)
        
        # Step 4: Category-based priority assessment
        category_priority = self._assess_category_priority(category)
        
        # Step 5: Use AutoGen for comprehensive analysis
        prompt = prompt_templates.breaking_news_detection(
            article_title=title,
            article_content=content,
            published_time=str(published_at) if published_at else "Unknown",
            source=source
        )
        
        try:
            if not self._initialized:
                logger.warning("Agent not initialized, initializing now...")
                if not self.initialize():
                    logger.error("Failed to initialize agent, using fallback")
                    return self._fallback_breaking_news_detection(
                        recency_score, source_score, urgency_score, category_priority
                    )
            
            # Use AutoGen to process the breaking news detection request
            response = self.process(prompt, context={"article_id": article_id})
            
            if not response:
                logger.warning("AutoGen returned no response, using fallback detection")
                return self._fallback_breaking_news_detection(
                    recency_score, source_score, urgency_score, category_priority
                )
            
            # Parse AutoGen response
            detection_result = self._parse_detection_response(
                response, recency_score, source_score, urgency_score, category_priority
            )
            
            logger.info(
                f"Breaking news detection complete: is_breaking={detection_result['is_breaking']}, "
                f"priority={detection_result['priority']}"
            )
            
            return detection_result
            
        except Exception as e:
            logger.error(f"AutoGen processing failed: {e}, using fallback")
            return self._fallback_breaking_news_detection(
                recency_score, source_score, urgency_score, category_priority
            )
    
    def _check_recency(self, published_at: Any) -> float:
        """
        Check if article is recent (within last 30 minutes)
        
        Args:
            published_at: Published timestamp
        
        Returns:
            Recency score (0.0-1.0)
        """
        if not published_at:
            return 0.0
        
        try:
            # Parse published_at if it's a string
            if isinstance(published_at, str):
                # Try common datetime formats
                for fmt in ["%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S.%f"]:
                    try:
                        published_at = datetime.strptime(published_at, fmt)
                        break
                    except ValueError:
                        continue
                else:
                    # If parsing fails, return 0
                    return 0.0
            
            # Calculate time difference
            now = datetime.utcnow()
            if isinstance(published_at, datetime):
                time_diff = now - published_at
            else:
                return 0.0
            
            # Check if within 30 minutes
            if time_diff <= timedelta(minutes=30):
                # Score decreases with time
                minutes_ago = time_diff.total_seconds() / 60
                score = max(0.0, 1.0 - (minutes_ago / 30.0))
                return score
            else:
                return 0.0
                
        except Exception as e:
            logger.warning(f"Error checking recency: {e}")
            return 0.0
    
    def _check_source_authority(self, source: str) -> float:
        """
        Check source authority
        
        Args:
            source: Source name
        
        Returns:
            Authority score (0.0-1.0)
        """
        if not source:
            return 0.5  # Unknown source, neutral score
        
        source_lower = source.lower()
        
        # Check if source is in high-authority list
        for auth_source in self.HIGH_AUTHORITY_SOURCES:
            if auth_source in source_lower:
                return 1.0
        
        # Check for known news organizations
        news_indicators = ["news", "times", "post", "tribune", "herald", "journal"]
        if any(indicator in source_lower for indicator in news_indicators):
            return 0.7
        
        return 0.5  # Default moderate score
    
    def _check_urgency_indicators(self, title: str, content: str) -> float:
        """
        Check for urgency indicators in title and content
        
        Args:
            title: Article title
            content: Article content
        
        Returns:
            Urgency score (0.0-1.0)
        """
        text = f"{title} {content}".lower()
        
        urgency_count = sum(1 for keyword in self.URGENCY_KEYWORDS if keyword in text)
        
        # Score based on number of urgency keywords found
        if urgency_count >= 3:
            return 1.0
        elif urgency_count == 2:
            return 0.8
        elif urgency_count == 1:
            return 0.6
        else:
            return 0.3
    
    def _assess_category_priority(self, category: str) -> Optional[str]:
        """
        Assess priority based on category
        
        Args:
            category: Article category
        
        Returns:
            Priority level (critical/high/medium) or None
        """
        if not category:
            return None
        
        category_lower = category.lower()
        
        # Check critical categories
        for crit_cat in self.CRITICAL_CATEGORIES:
            if crit_cat.lower() in category_lower:
                return "critical"
        
        # Check high categories
        for high_cat in self.HIGH_CATEGORIES:
            if high_cat.lower() in category_lower:
                return "high"
        
        # Check medium categories
        for med_cat in self.MEDIUM_CATEGORIES:
            if med_cat.lower() in category_lower:
                return "medium"
        
        return None
    
    def _parse_detection_response(
        self,
        response: str,
        recency_score: float,
        source_score: float,
        urgency_score: float,
        category_priority: Optional[str]
    ) -> Dict[str, Any]:
        """
        Parse AutoGen response for breaking news detection
        
        Args:
            response: AutoGen response
            recency_score: Calculated recency score
            source_score: Calculated source score
            urgency_score: Calculated urgency score
            category_priority: Category-based priority
        
        Returns:
            Detection result dictionary
        """
        is_breaking = False
        priority = None
        reasoning = ""
        
        try:
            # Extract breaking flag
            breaking_match = re.search(r'breaking:\s*(true|false)', response, re.IGNORECASE)
            if breaking_match:
                is_breaking = breaking_match.group(1).lower() == "true"
            
            # Extract priority
            priority_match = re.search(r'priority:\s*(critical|high|medium|none)', response, re.IGNORECASE)
            if priority_match:
                priority_str = priority_match.group(1).lower()
                if priority_str != "none":
                    priority = priority_str
            
            # Extract reasoning
            reasoning_match = re.search(r'reasoning:\s*(.+?)(?:\n|$)', response, re.IGNORECASE | re.DOTALL)
            if reasoning_match:
                reasoning = reasoning_match.group(1).strip()
            
            # If AutoGen didn't detect breaking news, use fallback logic
            if not is_breaking:
                # Combine scores to determine if breaking
                combined_score = (recency_score * 0.4) + (source_score * 0.2) + (urgency_score * 0.4)
                
                if combined_score >= 0.7 and recency_score >= 0.5:
                    is_breaking = True
                    # Determine priority
                    if not priority:
                        if category_priority:
                            priority = category_priority
                        elif combined_score >= 0.9:
                            priority = "critical"
                        elif combined_score >= 0.8:
                            priority = "high"
                        else:
                            priority = "medium"
            
            # Ensure priority is set if breaking
            if is_breaking and not priority:
                if category_priority:
                    priority = category_priority
                elif recency_score >= 0.8 and urgency_score >= 0.8:
                    priority = "critical"
                elif recency_score >= 0.6 and urgency_score >= 0.6:
                    priority = "high"
                else:
                    priority = "medium"
            
            return {
                "is_breaking": is_breaking,
                "priority": priority,
                "reasoning": reasoning or f"Recency: {recency_score:.2f}, Source: {source_score:.2f}, Urgency: {urgency_score:.2f}",
                "scores": {
                    "recency": recency_score,
                    "source": source_score,
                    "urgency": urgency_score
                }
            }
            
        except Exception as e:
            logger.error(f"Error parsing detection response: {e}")
            return self._fallback_breaking_news_detection(
                recency_score, source_score, urgency_score, category_priority
            )
    
    def _fallback_breaking_news_detection(
        self,
        recency_score: float,
        source_score: float,
        urgency_score: float,
        category_priority: Optional[str]
    ) -> Dict[str, Any]:
        """
        Fallback breaking news detection using heuristic scores
        
        Args:
            recency_score: Recency score
            source_score: Source authority score
            urgency_score: Urgency indicator score
            category_priority: Category-based priority
        
        Returns:
            Detection result dictionary
        """
        # Combine scores
        combined_score = (recency_score * 0.4) + (source_score * 0.2) + (urgency_score * 0.4)
        
        is_breaking = combined_score >= 0.6 and recency_score >= 0.5
        
        priority = None
        if is_breaking:
            if category_priority:
                priority = category_priority
            elif combined_score >= 0.9:
                priority = "critical"
            elif combined_score >= 0.8:
                priority = "high"
            else:
                priority = "medium"
        
        return {
            "is_breaking": is_breaking,
            "priority": priority,
            "reasoning": f"Fallback detection: Combined score {combined_score:.2f}",
            "scores": {
                "recency": recency_score,
                "source": source_score,
                "urgency": urgency_score
            }
        }
    
    def update_article_breaking_news(
        self,
        article_id: str,
        detection_result: Dict[str, Any]
    ) -> bool:
        """
        Update article with breaking news detection results
        
        Args:
            article_id: Article ID
            detection_result: Detection result dictionary
        
        Returns:
            True if successful
        """
        try:
            # Lazy import to avoid Python 3.13 compatibility issues
            from app.database.connection import get_db
            from app.database.models import Article as ArticleModel
            
            is_breaking = detection_result.get("is_breaking", False)
            priority_str = detection_result.get("priority")
            
            # Convert priority to enum
            priority_enum = None
            if priority_str:
                try:
                    priority_enum = BreakingNewsPriorityEnum(priority_str)
                except ValueError:
                    logger.warning(f"Invalid priority value: {priority_str}")
            
            with get_db() as db:
                article = db.query(ArticleModel).filter(ArticleModel.id == article_id).first()
                
                if not article:
                    logger.warning(f"Article {article_id} not found in database")
                    return False
                
                # Update breaking news fields
                article.is_breaking = is_breaking
                article.breaking_news_priority = priority_enum
                
                db.commit()
                logger.info(
                    f"Updated breaking news for article {article_id}: "
                    f"is_breaking={is_breaking}, priority={priority_str}"
                )
                return True
                
        except Exception as e:
            logger.error(f"Error updating article breaking news: {e}")
            return False


# Global instance
breaking_news_detector_agent = BreakingNewsDetectorAgent()

