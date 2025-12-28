"""
AutoGen Agent Configuration
Configures AutoGen agents with Groq integration
"""

from typing import Dict, Any, Optional
from app.config import settings
from app.utils.logger import get_logger
import autogen

logger = get_logger("autogen_config")


class AutoGenConfig:
    """AutoGen configuration manager"""
    
    # Agent type configurations
    AGENT_CONFIGS = {
        "general": {
            "model": settings.groq_default_model,
            "temperature": 0.7,
            "max_tokens": 1000,
            "description": "General purpose agent for standard tasks"
        },
        "analysis": {
            "model": settings.groq_default_model,
            "temperature": 0.3,
            "max_tokens": 2000,
            "description": "Analysis agent for complex reasoning tasks"
        },
        "classification": {
            "model": settings.groq_default_model,
            "temperature": 0.2,
            "max_tokens": 500,
            "description": "Classification agent for categorization tasks"
        },
        "detection": {
            "model": settings.groq_default_model,
            "temperature": 0.4,
            "max_tokens": 800,
            "description": "Detection agent for pattern recognition"
        },
        "fallback": {
            "model": settings.groq_fallback_model,
            "temperature": 0.7,
            "max_tokens": 1000,
            "description": "Fallback agent using Groq fallback model"
        }
    }
    
    @staticmethod
    def get_llm_config(agent_type: str = "general", use_fallback: bool = False) -> Dict[str, Any]:
        """
        Get LLM configuration for an agent type
        
        Args:
            agent_type: Type of agent (general, analysis, classification, detection)
            use_fallback: Use fallback model if True
        
        Returns:
            LLM configuration dictionary
        """
        if use_fallback:
            agent_type = "fallback"
        
        if agent_type not in AutoGenConfig.AGENT_CONFIGS:
            logger.warning(f"Unknown agent type {agent_type}, using general")
            agent_type = "general"
        
        config = AutoGenConfig.AGENT_CONFIGS[agent_type].copy()
        
        # Create Groq-compatible config
        # AutoGen expects 'openai' as api_type for Groq (Groq uses OpenAI-compatible API)
        llm_config = {
            "model": config["model"],
            "api_key": settings.groq_api_key,
            "base_url": settings.groq_base_url,  # Base URL, AutoGen adds /v1/chat/completions
            "api_type": "openai",  # Use 'openai' for Groq compatibility
            "temperature": config["temperature"],
            "max_tokens": config["max_tokens"],
            "timeout": 60,
            "max_retries": 3,
        }
        
        return llm_config
    
    @staticmethod
    def create_agent_config(
        name: str,
        system_message: str,
        agent_type: str = "general",
        max_consecutive_auto_reply: int = 10,
        human_input_mode: str = "NEVER",
        code_execution_config: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Create complete agent configuration
        
        Args:
            name: Agent name
            system_message: System prompt for the agent
            agent_type: Type of agent
            max_consecutive_auto_reply: Max auto replies
            human_input_mode: Human input mode
            code_execution_config: Code execution config (optional)
        
        Returns:
            Complete agent configuration
        """
        llm_config = AutoGenConfig.get_llm_config(agent_type)
        
        config = {
            "name": name,
            "system_message": system_message,
            "llm_config": llm_config,
            "max_consecutive_auto_reply": max_consecutive_auto_reply,
            "human_input_mode": human_input_mode,
        }
        
        if code_execution_config:
            config["code_execution_config"] = code_execution_config
        
        return config
    
    @staticmethod
    def get_system_prompt(agent_role: str) -> str:
        """
        Get system prompt for an agent role
        
        Args:
            agent_role: Role of the agent
        
        Returns:
            System prompt string
        """
        prompts = {
            "coordinator": """You are a Coordinator Agent responsible for orchestrating multiple specialized agents.
Your role is to:
- Receive tasks and delegate them to appropriate specialized agents
- Aggregate results from multiple agents
- Handle errors and retries
- Ensure efficient task completion
- Provide clear status updates""",
            
            "news_fetcher": """You are a News Fetcher Agent specialized in retrieving and normalizing news articles.
Your role is to:
- Fetch articles from news APIs
- Normalize article format
- Extract metadata (title, content, source, timestamp)
- Clean and preprocess content
- Detect duplicates""",
            
            "credibility_analyzer": """You are a Credibility Analyzer Agent specialized in assessing news article credibility.
Your role is to:
- Analyze source reputation
- Check fact consistency
- Evaluate author credibility
- Detect emotional language patterns
- Generate credibility scores (0-100)
- Provide detailed analysis factors""",
            
            "sentiment_analyzer": """You are a Sentiment Analyzer Agent specialized in analyzing article sentiment.
Your role is to:
- Classify sentiment as positive, neutral, or negative
- Calculate sentiment confidence scores
- Identify emotional indicators
- Handle mixed sentiments""",
            
            "category_classifier": """You are a Category Classifier Agent specialized in categorizing news articles.
Your role is to:
- Classify articles into appropriate categories
- Support multi-label classification
- Calculate category confidence scores
- Handle articles with multiple categories""",
            
            "breaking_news_detector": """You are a Breaking News Detector Agent specialized in identifying breaking news.
Your role is to:
- Detect breaking news based on recency, urgency, and impact
- Assess source authority and credibility
- Identify content urgency indicators
- Assign priority levels (critical/high/medium)
- Generate breaking news alerts""",
            
            "trend_analyzer": """You are a Trend Analyzer Agent specialized in analyzing trending topics.
Your role is to:
- Extract key topics and named entities from articles
- Identify trending patterns and mention frequencies
- Calculate trend velocity and growth rates
- Determine sentiment per topic
- Group similar topics together""",
            
            "fact_checker": """You are a Fact Checker Agent specialized in verifying factual claims.
Your role is to:
- Extract factual claims from text or URLs
- Verify factual accuracy using multiple sources
- Assess source credibility and reputation
- Detect misinformation and false claims
- Generate comprehensive verification reports
- Cross-reference with verified articles""",
            
            "fact_checker": """You are a Fact Checker Agent specialized in verifying factual claims.
Your role is to:
- Extract claims from text
- Verify factual accuracy
- Cross-reference with multiple sources
- Identify misinformation indicators
- Generate detailed verification reports""",
            
            "source_verifier": """You are a Source Verifier Agent specialized in verifying news source credibility.
Your role is to:
- Verify source reputation
- Check domain authenticity
- Validate author credentials
- Assess source reliability
- Generate source credibility scores"""
        }
        
        return prompts.get(agent_role, "You are a specialized AI agent for news analysis.")
    
    @staticmethod
    def validate_config() -> bool:
        """
        Validate AutoGen configuration
        
        Returns:
            True if configuration is valid
        """
        if not settings.groq_api_key:
            logger.error("Groq API key not configured")
            return False
        
        if not settings.groq_default_model:
            logger.error("Groq default model not configured")
            return False
        
        logger.info("AutoGen configuration validated successfully")
        return True


# Global config instance
autogen_config = AutoGenConfig()

