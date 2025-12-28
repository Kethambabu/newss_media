"""
Category Classifier Agent
Classifies news articles into categories with multi-label support
"""

import re
import json
from typing import Dict, Any, List, Optional
from app.agents.base_agent import BaseAgent
from app.services.groq_client import groq_client
from app.services.prompt_templates import prompt_templates
from app.utils.logger import get_logger

logger = get_logger("category_classifier")


class CategoryClassifierAgent(BaseAgent):
    """Agent for classifying articles into categories"""
    
    # Category taxonomy as per implementation plan
    VALID_CATEGORIES = [
        "Technology",
        "Politics",
        "Environment",
        "Finance",
        "Health",
        "Sports",
        "Entertainment",
        "Science",
        "Education",
        "Other"
    ]
    
    def __init__(self):
        """Initialize Category Classifier Agent"""
        super().__init__(
            name="CategoryClassifier",
            role="category_classifier",
            agent_type="classification",  # Classification type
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
        
        logger.info("Category Classifier Agent initialized successfully")
        return True
    
    def classify_category(
        self,
        article: Dict[str, Any],
        article_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Classify article into categories
        
        Args:
            article: Article dictionary with title, content, etc.
            article_id: Optional article ID if already stored
        
        Returns:
            Category classification result with primary, secondary categories, and confidence
        """
        logger.info(f"Classifying category for article: {article.get('title', '')[:50]}...")
        
        title = article.get("title", "")
        content = article.get("content", "") or article.get("summary", "")
        
        if not title and not content:
            logger.warning("No content provided for category classification")
            return {
                "primary": "Other",
                "secondary": [],
                "confidence": 50,
                "all_categories": ["Other"],
                "reasoning": "No content available for classification"
            }
        
        # Use prompt template for category classification
        prompt = prompt_templates.category_classification(
            article_title=title,
            article_content=content
        )
        
        # Use AutoGen process() method to generate category classification
        try:
            if not self._initialized:
                logger.warning("Agent not initialized, initializing now...")
                if not self.initialize():
                    logger.error("Failed to initialize agent, using fallback")
                    return self._fallback_category_classification(title, content)
            
            # Use AutoGen to process the classification request
            response = self.process(prompt, context={"article_id": article_id})
            
            if not response:
                logger.warning("AutoGen returned no response, using fallback classification")
                return self._fallback_category_classification(title, content)
            
            # Parse AutoGen response
            classification_result = self._parse_classification_response(response, title, content)
            
            logger.info(
                f"Category classification complete: primary={classification_result['primary']}, "
                f"secondary={len(classification_result['secondary'])} categories, "
                f"confidence={classification_result['confidence']}"
            )
            
            return classification_result
            
        except Exception as e:
            logger.error(f"AutoGen processing failed: {e}, using fallback")
            return self._fallback_category_classification(title, content)
    
    def _parse_classification_response(
        self,
        response: str,
        title: str,
        content: str
    ) -> Dict[str, Any]:
        """
        Parse LLM response to extract category classification
        
        Args:
            response: LLM response text
            title: Article title
            content: Article content
        
        Returns:
            Parsed classification result dictionary
        """
        response_lower = response.lower()
        
        # Extract primary category
        primary = "Other"  # Default
        primary_match = re.search(r'primary[:\s]+([^\n]+)', response_lower)
        if primary_match:
            primary = primary_match.group(1).strip()
            # Clean up the category name
            primary = self._normalize_category(primary)
        else:
            # Try to find category in text
            for category in self.VALID_CATEGORIES:
                if category.lower() in response_lower:
                    primary = category
                    break
        
        # Extract secondary categories
        secondary = []
        secondary_match = re.search(r'secondary[:\s]+([^\n]+)', response_lower, re.IGNORECASE)
        if secondary_match:
            secondary_str = secondary_match.group(1).strip()
            if secondary_str.lower() not in ["none", "null", "n/a", ""]:
                # Parse comma-separated categories
                secondary_categories = [cat.strip() for cat in secondary_str.split(",")]
                for cat in secondary_categories:
                    normalized = self._normalize_category(cat)
                    if normalized and normalized != primary and normalized in self.VALID_CATEGORIES:
                        secondary.append(normalized)
        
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
        
        # Extract reasoning
        reasoning = self._extract_reasoning(response)
        
        # Combine all categories
        all_categories = [primary]
        all_categories.extend([cat for cat in secondary if cat not in all_categories])
        
        return {
            "primary": primary,
            "secondary": secondary,
            "all_categories": all_categories,
            "confidence": confidence,
            "reasoning": reasoning
        }
    
    def _normalize_category(self, category: str) -> Optional[str]:
        """
        Normalize category name to match valid categories
        
        Args:
            category: Raw category string
        
        Returns:
            Normalized category name or None if invalid
        """
        if not category:
            return None
        
        category = category.strip()
        category_lower = category.lower()
        
        # Direct match
        for valid_cat in self.VALID_CATEGORIES:
            if valid_cat.lower() == category_lower:
                return valid_cat
        
        # Partial match / aliases
        category_mapping = {
            "tech": "Technology",
            "it": "Technology",
            "computer": "Technology",
            "software": "Technology",
            "ai": "Technology",
            "artificial intelligence": "Technology",
            "political": "Politics",
            "government": "Politics",
            "election": "Politics",
            "climate": "Environment",
            "environmental": "Environment",
            "green": "Environment",
            "financial": "Finance",
            "economy": "Finance",
            "economic": "Finance",
            "money": "Finance",
            "banking": "Finance",
            "medical": "Health",
            "healthcare": "Health",
            "medicine": "Health",
            "sport": "Sports",
            "athletic": "Sports",
            "movie": "Entertainment",
            "film": "Entertainment",
            "music": "Entertainment",
            "tv": "Entertainment",
            "television": "Entertainment",
            "scientific": "Science",
            "research": "Science",
            "academic": "Education",
            "school": "Education",
            "university": "Education",
            "business": "Finance",  # Business maps to Finance
        }
        
        # Check for partial matches
        for key, value in category_mapping.items():
            if key in category_lower:
                return value
        
        # If no match found, return "Other"
        return "Other"
    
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
            r'reasoning[:\s]+(.+?)(?:\n|$|primary|secondary|confidence)',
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
        
        return response[:200] if response else "Category classification completed"
    
    def _fallback_category_classification(
        self,
        title: str,
        content: str
    ) -> Dict[str, Any]:
        """
        Fallback category classification using keyword matching when LLM fails
        
        Args:
            title: Article title
            content: Article content
        
        Returns:
            Classification result using heuristics
        """
        logger.info("Using fallback category classification")
        
        text = f"{title} {content}".lower()
        
        # Category keywords mapping
        category_keywords = {
            "Technology": [
                "technology", "tech", "computer", "software", "internet", "digital",
                "ai", "artificial intelligence", "machine learning", "algorithm",
                "app", "software", "hardware", "device", "smartphone", "laptop"
            ],
            "Politics": [
                "politics", "political", "government", "election", "vote", "senate",
                "congress", "president", "minister", "policy", "law", "legislation"
            ],
            "Environment": [
                "environment", "climate", "global warming", "pollution", "carbon",
                "renewable", "solar", "wind", "green", "sustainability", "emission"
            ],
            "Finance": [
                "finance", "financial", "economy", "economic", "money", "bank",
                "stock", "market", "investment", "business", "profit", "revenue",
                "dollar", "currency", "trading"
            ],
            "Health": [
                "health", "medical", "medicine", "doctor", "hospital", "disease",
                "treatment", "patient", "healthcare", "drug", "vaccine", "covid"
            ],
            "Sports": [
                "sports", "sport", "football", "basketball", "soccer", "tennis",
                "olympics", "athlete", "game", "match", "championship", "tournament"
            ],
            "Entertainment": [
                "entertainment", "movie", "film", "music", "celebrity", "actor",
                "tv", "television", "show", "concert", "award", "oscar", "grammy"
            ],
            "Science": [
                "science", "scientific", "research", "study", "discovery", "experiment",
                "scientist", "laboratory", "physics", "chemistry", "biology", "space"
            ],
            "Education": [
                "education", "school", "university", "college", "student", "teacher",
                "academic", "learning", "degree", "curriculum", "campus"
            ]
        }
        
        # Count keyword matches for each category
        category_scores = {}
        for category, keywords in category_keywords.items():
            score = sum(1 for keyword in keywords if keyword in text)
            if score > 0:
                category_scores[category] = score
        
        # Determine primary category
        if category_scores:
            primary = max(category_scores.items(), key=lambda x: x[1])[0]
            max_score = category_scores[primary]
            
            # Calculate confidence based on score
            confidence = min(80, 50 + max_score * 5)
            
            # Get secondary categories (other categories with significant scores)
            secondary = [
                cat for cat, score in category_scores.items()
                if cat != primary and score >= max_score * 0.5
            ]
            
            reasoning = f"Heuristic classification: {max_score} keyword matches for {primary}"
        else:
            primary = "Other"
            confidence = 50
            secondary = []
            reasoning = "No category keywords found - defaulting to Other"
        
        all_categories = [primary]
        all_categories.extend(secondary)
        
        return {
            "primary": primary,
            "secondary": secondary,
            "all_categories": all_categories,
            "confidence": confidence,
            "reasoning": reasoning
        }
    
    def validate_category(self, category: str) -> bool:
        """
        Validate if a category is in the valid taxonomy
        
        Args:
            category: Category name to validate
        
        Returns:
            True if valid, False otherwise
        """
        return category in self.VALID_CATEGORIES
    
    def get_all_categories(self) -> List[str]:
        """
        Get list of all valid categories
        
        Returns:
            List of valid category names
        """
        return self.VALID_CATEGORIES.copy()
    
    def update_article_category(
        self,
        article_id: str,
        classification_result: Dict[str, Any]
    ) -> bool:
        """
        Update article category in database
        
        Args:
            article_id: Article ID
            classification_result: Classification result dictionary
        
        Returns:
            True if successful
        """
        try:
            # Lazy import to avoid Python 3.13 compatibility issues
            from app.database.connection import get_db
            from app.database.models import Article as ArticleModel
            
            primary_category = classification_result.get("primary", "Other")
            
            # Validate category
            if not self.validate_category(primary_category):
                logger.warning(f"Invalid category: {primary_category}, using 'Other'")
                primary_category = "Other"
            
            with get_db() as db:
                article = db.query(ArticleModel).filter(ArticleModel.id == article_id).first()
                if article:
                    article.category = primary_category
                    
                    # Store secondary categories in tags field as JSON
                    secondary = classification_result.get("secondary", [])
                    if secondary:
                        tags_data = {
                            "secondary_categories": secondary,
                            "all_categories": classification_result.get("all_categories", [primary_category]),
                            "confidence": classification_result.get("confidence", 0)
                        }
                        article.tags = json.dumps(tags_data)
                    
                    db.commit()
                    logger.info(
                        f"Updated category for article {article_id}: {primary_category} "
                        f"(confidence: {classification_result.get('confidence', 0)})"
                    )
                    return True
                else:
                    logger.warning(f"Article {article_id} not found in database")
                    return False
                    
        except Exception as e:
            logger.error(f"Failed to update article category: {e}")
            return False


# Global Category Classifier Agent instance
category_classifier_agent = CategoryClassifierAgent()

