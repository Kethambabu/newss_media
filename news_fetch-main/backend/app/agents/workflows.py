"""
Workflow Definitions for Coordinator Agent
Predefined workflows for different scenarios
"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from app.utils.logger import get_logger

logger = get_logger("workflows")


class WorkflowDefinitions:
    """Predefined workflow templates for common scenarios"""
    
    @staticmethod
    def new_article_processing_workflow(article: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Workflow for processing a new article through all analysis agents
        
        Args:
            article: Article dictionary with title, content, source, etc.
        
        Returns:
            List of workflow steps
        """
        return [
            {
                "step_id": "source_verification",
                "agent_id": "source_verifier",
                "task": f"Verify source credibility for: {article.get('source', 'Unknown')}",
                "context": {
                    "source_name": article.get("source"),
                    "source_url": article.get("article_url"),
                    "author": article.get("author")
                }
            },
            {
                "step_id": "credibility_analysis",
                "agent_id": "credibility_analyzer",
                "task": f"Analyze credibility of article: {article.get('title', '')[:100]}",
                "context": {"article": article},
                "depends_on": ["source_verification"]
            },
            {
                "step_id": "sentiment_analysis",
                "agent_id": "sentiment_analyzer",
                "task": f"Analyze sentiment of article: {article.get('title', '')[:100]}",
                "context": {"article": article}
            },
            {
                "step_id": "category_classification",
                "agent_id": "category_classifier",
                "task": f"Classify article into categories: {article.get('title', '')[:100]}",
                "context": {"article": article}
            },
            {
                "step_id": "breaking_news_detection",
                "agent_id": "breaking_news_detector",
                "task": f"Detect if this is breaking news: {article.get('title', '')[:100]}",
                "context": {"article": article},
                "depends_on": ["credibility_analysis", "category_classification"]
            },
            {
                "step_id": "trend_analysis",
                "agent_id": "trend_analyzer",
                "task": "Update trend analysis with new article",
                "context": {"article": article},
                "depends_on": ["category_classification"]
            }
        ]
    
    @staticmethod
    def user_verification_request_workflow(
        input_type: str,
        input_content: str
    ) -> List[Dict[str, Any]]:
        """
        Workflow for user verification request (URL or text)
        
        Args:
            input_type: "url" or "text"
            input_content: URL string or text content
        
        Returns:
            List of workflow steps
        """
        return [
            {
                "step_id": "fact_checking",
                "agent_id": "fact_checker",
                "task": f"Verify {input_type}: {input_content[:100]}",
                "context": {
                    "input_type": input_type,
                    "input_content": input_content
                }
            },
            {
                "step_id": "source_verification",
                "agent_id": "source_verifier",
                "task": "Verify source credibility",
                "context": {
                    "input_type": input_type,
                    "input_content": input_content
                },
                "depends_on": ["fact_checking"]
            },
            {
                "step_id": "credibility_analysis",
                "agent_id": "credibility_analyzer",
                "task": "Analyze overall credibility",
                "context": {
                    "input_type": input_type,
                    "input_content": input_content
                },
                "depends_on": ["fact_checking", "source_verification"]
            }
        ]
    
    @staticmethod
    def batch_processing_workflow(
        articles: List[Dict[str, Any]],
        batch_size: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Workflow for batch processing multiple articles
        
        Args:
            articles: List of article dictionaries
            batch_size: Number of articles to process in parallel
        
        Returns:
            List of workflow steps
        """
        steps = []
        
        # Process articles in batches
        for i in range(0, len(articles), batch_size):
            batch = articles[i:i + batch_size]
            batch_id = f"batch_{i // batch_size}"
            
            # Parallel analysis for each article in batch
            for j, article in enumerate(batch):
                article_id = f"{batch_id}_article_{j}"
                
                steps.extend([
                    {
                        "step_id": f"{article_id}_sentiment",
                        "agent_id": "sentiment_analyzer",
                        "task": f"Analyze sentiment: {article.get('title', '')[:50]}",
                        "context": {"article": article}
                    },
                    {
                        "step_id": f"{article_id}_category",
                        "agent_id": "category_classifier",
                        "task": f"Classify category: {article.get('title', '')[:50]}",
                        "context": {"article": article}
                    },
                    {
                        "step_id": f"{article_id}_credibility",
                        "agent_id": "credibility_analyzer",
                        "task": f"Analyze credibility: {article.get('title', '')[:50]}",
                        "context": {"article": article},
                        "depends_on": [f"{article_id}_category"]
                    }
                ])
            
            # Trend analysis after batch completes
            if i + batch_size < len(articles):
                steps.append({
                    "step_id": f"{batch_id}_trends",
                    "agent_id": "trend_analyzer",
                    "task": f"Update trends for batch {batch_id}",
                    "context": {"articles": batch},
                    "depends_on": [f"{batch_id}_article_{j}_category" for j in range(len(batch))]
                })
        
        return steps
    
    @staticmethod
    def real_time_update_workflow(
        article_id: str,
        update_type: str
    ) -> List[Dict[str, Any]]:
        """
        Workflow for real-time updates (e.g., breaking news, trending updates)
        
        Args:
            article_id: ID of article to update
            update_type: Type of update ("breaking_news", "trending", "credibility")
        
        Returns:
            List of workflow steps
        """
        if update_type == "breaking_news":
            return [
                {
                    "step_id": "breaking_news_check",
                    "agent_id": "breaking_news_detector",
                    "task": f"Re-check breaking news status for article {article_id}",
                    "context": {"article_id": article_id}
                },
                {
                    "step_id": "update_trends",
                    "agent_id": "trend_analyzer",
                    "task": "Update trending topics",
                    "context": {"article_id": article_id},
                    "depends_on": ["breaking_news_check"]
                }
            ]
        elif update_type == "trending":
            return [
                {
                    "step_id": "trend_analysis",
                    "agent_id": "trend_analyzer",
                    "task": f"Analyze trends for article {article_id}",
                    "context": {"article_id": article_id}
                }
            ]
        elif update_type == "credibility":
            return [
                {
                    "step_id": "credibility_update",
                    "agent_id": "credibility_analyzer",
                    "task": f"Re-analyze credibility for article {article_id}",
                    "context": {"article_id": article_id}
                }
            ]
        else:
            return []

