"""
AutoGen Agents Package
Contains all specialized AI agents for news analysis
"""

from .base_agent import BaseAgent, AgentError
from .coordinator import CoordinatorAgent, coordinator
from .config import AutoGenConfig, autogen_config
from .news_fetcher import NewsFetcherAgent, news_fetcher_agent
from .credibility_analyzer import CredibilityAnalyzerAgent, credibility_analyzer_agent
from .sentiment_analyzer import SentimentAnalyzerAgent, sentiment_analyzer_agent
from .category_classifier import CategoryClassifierAgent, category_classifier_agent
from .breaking_news_detector import BreakingNewsDetectorAgent, breaking_news_detector_agent
from .trend_analyzer import TrendAnalyzerAgent, trend_analyzer_agent
from .fact_checker import FactCheckerAgent, fact_checker_agent
from .source_verifier import SourceVerifierAgent, source_verifier_agent

__all__ = [
    "BaseAgent",
    "AgentError",
    "CoordinatorAgent",
    "coordinator",
    "AutoGenConfig",
    "autogen_config",
    "NewsFetcherAgent",
    "news_fetcher_agent",
    "CredibilityAnalyzerAgent",
    "credibility_analyzer_agent",
    "SentimentAnalyzerAgent",
    "sentiment_analyzer_agent",
    "CategoryClassifierAgent",
    "category_classifier_agent",
    "BreakingNewsDetectorAgent",
    "breaking_news_detector_agent",
    "TrendAnalyzerAgent",
    "trend_analyzer_agent",
    "FactCheckerAgent",
    "fact_checker_agent",
    "SourceVerifierAgent",
    "source_verifier_agent",
]
