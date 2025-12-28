"""
Sentiment Analyzer Agent
Analyzes news articles and determines sentiment (positive/neutral/negative) with confidence scores
"""

import re
from typing import Dict, Any, Optional
from app.agents.base_agent import BaseAgent
from app.services.groq_client import groq_client
from app.services.prompt_templates import prompt_templates
from app.utils.logger import get_logger
from app.database.models import SentimentEnum

logger = get_logger("sentiment_analyzer")


class SentimentAnalyzerAgent(BaseAgent):
    """Agent for analyzing article sentiment"""
    
    def __init__(self):
        """Initialize Sentiment Analyzer Agent"""
        super().__init__(
            name="SentimentAnalyzer",
            role="sentiment_analyzer",
            agent_type="classification",  # Classification type for sentiment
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
        
        logger.info("Sentiment Analyzer Agent initialized successfully")
        return True
    
    def analyze_sentiment(
        self,
        article: Dict[str, Any],
        article_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Analyze article sentiment using AutoGen
        
        Args:
            article: Article dictionary with title, content, etc.
            article_id: Optional article ID if already stored
        
        Returns:
            Sentiment analysis result with label, confidence, and indicators
        """
        logger.info(f"Analyzing sentiment for article: {article.get('title', '')[:50]}...")
        
        title = article.get("title", "")
        content = article.get("content", "") or article.get("summary", "")
        
        if not title and not content:
            logger.warning("No content provided for sentiment analysis")
            return {
                "sentiment": "neutral",
                "confidence": 50,
                "indicators": [],
                "reasoning": "No content available for analysis"
            }
        
        # Use prompt template for sentiment analysis
        prompt = prompt_templates.sentiment_analysis(
            article_title=title,
            article_content=content
        )
        
        # Use AutoGen process() method to generate sentiment analysis
        try:
            if not self._initialized:
                logger.warning("Agent not initialized, initializing now...")
                if not self.initialize():
                    logger.error("Failed to initialize agent, using fallback")
                    return self._fallback_sentiment_analysis(title, content)
            
            # Use AutoGen to process the sentiment analysis request
            response = self.process(prompt, context={"article_id": article_id})
            
            if not response:
                logger.warning("AutoGen returned no response, using fallback analysis")
                return self._fallback_sentiment_analysis(title, content)
            
            # Parse AutoGen response
            sentiment_result = self._parse_sentiment_response(response, title, content)
            
            logger.info(
                f"Sentiment analysis complete: sentiment={sentiment_result['sentiment']}, "
                f"confidence={sentiment_result['confidence']}"
            )
            
            return sentiment_result
            
        except Exception as e:
            logger.error(f"AutoGen processing failed: {e}, using fallback")
            return self._fallback_sentiment_analysis(title, content)
    
    def _parse_sentiment_response(
        self,
        response: str,
        title: str,
        content: str
    ) -> Dict[str, Any]:
        """
        Parse LLM response to extract sentiment and confidence
        
        Args:
            response: LLM response text
            title: Article title
            content: Article content
        
        Returns:
            Parsed sentiment result dictionary
        """
        response_lower = response.lower()
        
        # Extract sentiment label
        sentiment = "neutral"  # Default
        if "sentiment: positive" in response_lower or "sentiment:positive" in response_lower:
            sentiment = "positive"
        elif "sentiment: negative" in response_lower or "sentiment:negative" in response_lower:
            sentiment = "negative"
        elif "sentiment: neutral" in response_lower or "sentiment:neutral" in response_lower:
            sentiment = "neutral"
        else:
            # Try to find sentiment in text
            if any(word in response_lower for word in ["positive", "optimistic", "favorable", "good"]):
                sentiment = "positive"
            elif any(word in response_lower for word in ["negative", "pessimistic", "critical", "bad", "worst"]):
                sentiment = "negative"
            else:
                sentiment = "neutral"
        
        # Extract confidence score
        confidence = 50  # Default
        confidence_match = re.search(r'confidence[:\s]+(\d+)', response_lower)
        if confidence_match:
            confidence = int(confidence_match.group(1))
            confidence = max(0, min(100, confidence))  # Clamp to 0-100
        else:
            # Try alternative patterns
            confidence_match = re.search(r'(\d+)%', response_lower)
            if confidence_match:
                confidence = int(confidence_match.group(1))
        
        # Extract emotional indicators
        indicators = self._extract_emotional_indicators(title, content, response)
        
        # Extract reasoning
        reasoning = self._extract_reasoning(response)
        
        return {
            "sentiment": sentiment,
            "confidence": confidence,
            "indicators": indicators,
            "reasoning": reasoning
        }
    
    def _extract_emotional_indicators(
        self,
        title: str,
        content: str,
        llm_response: str
    ) -> list:
        """
        Extract emotional indicators from text
        
        Args:
            title: Article title
            content: Article content
            llm_response: LLM analysis response
        
        Returns:
            List of emotional indicators
        """
        indicators = []
        text = f"{title} {content}".lower()
        
        # Positive indicators
        positive_words = [
            "success", "achievement", "growth", "improvement", "breakthrough",
            "victory", "win", "gain", "profit", "increase", "rise", "up",
            "excellent", "great", "amazing", "wonderful", "best", "better"
        ]
        
        # Negative indicators
        negative_words = [
            "failure", "crisis", "decline", "loss", "decrease", "drop", "down",
            "problem", "issue", "concern", "worry", "threat", "danger",
            "worst", "terrible", "bad", "awful", "disaster", "crash"
        ]
        
        # Count indicators
        positive_count = sum(1 for word in positive_words if word in text)
        negative_count = sum(1 for word in negative_words if word in text)
        
        if positive_count > negative_count and positive_count > 0:
            indicators.append(f"Positive language detected ({positive_count} indicators)")
        elif negative_count > positive_count and negative_count > 0:
            indicators.append(f"Negative language detected ({negative_count} indicators)")
        
        # Check for mixed sentiment
        if positive_count > 0 and negative_count > 0:
            indicators.append("Mixed emotional indicators present")
        
        # Extract from LLM response if available
        if "emotional" in llm_response.lower() or "tone" in llm_response.lower():
            # Try to extract specific emotional descriptors
            emotional_patterns = [
                r'optimistic', r'pessimistic', r'neutral', r'balanced',
                r'upbeat', r'downbeat', r'critical', r'supportive'
            ]
            for pattern in emotional_patterns:
                if re.search(pattern, llm_response.lower()):
                    indicators.append(f"Tone: {pattern}")
                    break
        
        return indicators if indicators else ["Neutral tone detected"]
    
    def _extract_reasoning(self, response: str) -> str:
        """
        Extract reasoning from LLM response
        
        Args:
            response: LLM response text
        
        Returns:
            Reasoning string
        """
        # Try to find reasoning section
        reasoning_match = re.search(
            r'reasoning[:\s]+(.+?)(?:\n|$|sentiment|confidence)',
            response,
            re.IGNORECASE | re.DOTALL
        )
        
        if reasoning_match:
            reasoning = reasoning_match.group(1).strip()
            # Clean up the reasoning
            reasoning = re.sub(r'\s+', ' ', reasoning)
            return reasoning[:200]  # Limit length
        
        # Fallback: use first few sentences
        sentences = response.split('.')
        if len(sentences) > 1:
            return '. '.join(sentences[:2]).strip()[:200]
        
        return response[:200] if response else "Sentiment analysis completed"
    
    def _fallback_sentiment_analysis(
        self,
        title: str,
        content: str
    ) -> Dict[str, Any]:
        """
        Fallback sentiment analysis using heuristics when LLM fails
        
        Args:
            title: Article title
            content: Article content
        
        Returns:
            Sentiment result using heuristics
        """
        logger.info("Using fallback sentiment analysis")
        
        text = f"{title} {content}".lower()
        
        # Simple keyword-based analysis
        positive_keywords = [
            "success", "achievement", "growth", "improvement", "breakthrough",
            "victory", "win", "gain", "profit", "increase", "rise", "up",
            "excellent", "great", "amazing", "wonderful", "best", "better",
            "positive", "optimistic", "favorable"
        ]
        
        negative_keywords = [
            "failure", "crisis", "decline", "loss", "decrease", "drop", "down",
            "problem", "issue", "concern", "worry", "threat", "danger",
            "worst", "terrible", "bad", "awful", "disaster", "crash",
            "negative", "pessimistic", "critical"
        ]
        
        positive_count = sum(1 for keyword in positive_keywords if keyword in text)
        negative_count = sum(1 for keyword in negative_keywords if keyword in text)
        
        # Determine sentiment
        if positive_count > negative_count * 1.5:
            sentiment = "positive"
            confidence = min(70, 50 + positive_count * 5)
        elif negative_count > positive_count * 1.5:
            sentiment = "negative"
            confidence = min(70, 50 + negative_count * 5)
        else:
            sentiment = "neutral"
            confidence = 60
        
        indicators = []
        if positive_count > 0:
            indicators.append(f"Positive keywords: {positive_count}")
        if negative_count > 0:
            indicators.append(f"Negative keywords: {negative_count}")
        
        return {
            "sentiment": sentiment,
            "confidence": confidence,
            "indicators": indicators if indicators else ["Neutral tone"],
            "reasoning": f"Heuristic analysis: {positive_count} positive, {negative_count} negative keywords"
        }
    
    def handle_mixed_sentiment(
        self,
        sentiment_result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Handle cases where sentiment is mixed
        
        Args:
            sentiment_result: Initial sentiment result
        
        Returns:
            Updated sentiment result with mixed sentiment handling
        """
        indicators = sentiment_result.get("indicators", [])
        
        # Check if mixed sentiment indicators are present
        has_mixed = any("mixed" in ind.lower() for ind in indicators)
        
        if has_mixed:
            # For mixed sentiment, use neutral with lower confidence
            sentiment_result["sentiment"] = "neutral"
            sentiment_result["confidence"] = max(40, sentiment_result["confidence"] - 20)
            sentiment_result["indicators"].append("Mixed sentiment detected - defaulting to neutral")
        
        return sentiment_result
    
    def update_article_sentiment(
        self,
        article_id: str,
        sentiment_result: Dict[str, Any]
    ) -> bool:
        """
        Update article sentiment in database
        
        Args:
            article_id: Article ID
            sentiment_result: Sentiment analysis result
        
        Returns:
            True if successful
        """
        try:
            # Lazy import to avoid Python 3.13 compatibility issues
            from app.database.connection import get_db
            from app.database.models import Article as ArticleModel
            
            sentiment_value = sentiment_result.get("sentiment", "neutral")
            
            # Convert to enum
            try:
                sentiment_enum = SentimentEnum[sentiment_value.upper()]
            except KeyError:
                logger.warning(f"Invalid sentiment value: {sentiment_value}, defaulting to neutral")
                sentiment_enum = SentimentEnum.NEUTRAL
            
            with get_db() as db:
                article = db.query(ArticleModel).filter(ArticleModel.id == article_id).first()
                if article:
                    article.sentiment = sentiment_enum
                    db.commit()
                    logger.info(
                        f"Updated sentiment for article {article_id}: {sentiment_value} "
                        f"(confidence: {sentiment_result.get('confidence', 0)})"
                    )
                    return True
                else:
                    logger.warning(f"Article {article_id} not found in database")
                    return False
                    
        except Exception as e:
            logger.error(f"Failed to update article sentiment: {e}")
            return False


# Global Sentiment Analyzer Agent instance
sentiment_analyzer_agent = SentimentAnalyzerAgent()

