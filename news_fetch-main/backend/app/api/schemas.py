"""
Pydantic Schemas
Request and response models matching frontend interfaces

Phase 3.1: API Schema Design
All schemas are designed to match the frontend TypeScript interfaces exactly.
"""

from pydantic import BaseModel, Field, HttpUrl, field_validator, model_validator
from typing import Optional, List, Literal
from datetime import datetime


# ============================================================================
# Article Schemas
# ============================================================================

class ArticleBase(BaseModel):
    """
    Base article schema for creation
    
    Used for creating new articles in the database.
    """
    title: str = Field(..., min_length=1, max_length=500, description="Article title")
    source: str = Field(..., min_length=1, max_length=255, description="News source name")
    category: str = Field(..., min_length=1, max_length=100, description="Article category")
    summary: str = Field(..., min_length=1, description="Article summary")
    image_url: Optional[str] = Field(None, max_length=500, description="Article image URL")
    article_url: Optional[str] = Field(None, max_length=500, description="Original article URL")

    @field_validator('image_url', 'article_url')
    @classmethod
    def validate_url(cls, v):
        """Validate URL format if provided"""
        if v and not v.startswith(('http://', 'https://')):
            raise ValueError('URL must start with http:// or https://')
        return v


class ArticleCreate(ArticleBase):
    """
    Article creation schema for API requests
    
    Extends ArticleBase with additional fields for article creation.
    """
    content: Optional[str] = Field(None, description="Full article content")
    published_at: Optional[datetime] = Field(None, description="Publication timestamp")
    author: Optional[str] = Field(None, max_length=255, description="Article author")


class Article(ArticleBase):
    """
    Article response schema matching frontend NewsCard interface
    
    This schema matches the TypeScript interface used in NewsCard component:
    - id: string
    - title: string
    - source: string
    - category: string
    - timestamp: string (relative time like "2 min ago")
    - credibilityScore: number (0-100)
    - sentiment: "positive" | "neutral" | "negative"
    - verdict: "credible" | "suspicious" | "fake" (calculated from credibility_score)
    - breaking_news_priority: "critical" | "high" | "medium" | null
    - isBreaking?: boolean
    - isTrending?: boolean
    - summary: string
    - imageUrl?: string
    """
    id: str = Field(..., description="Unique article identifier")
    timestamp: str = Field(..., description="Relative time string (e.g., '2 min ago', '1 hour ago')")
    credibility_score: int = Field(..., ge=0, le=100, description="Credibility score (0-100)")
    sentiment: Literal["positive", "neutral", "negative"] = Field(..., description="Article sentiment")
    verdict: Literal["credible", "suspicious", "fake"] = Field(..., description="Fake news detection verdict (calculated from credibility_score)")
    breaking_news_priority: Optional[Literal["critical", "high", "medium"]] = Field(None, description="Breaking news priority level")
    is_breaking: Optional[bool] = Field(False, description="Whether article is breaking news")
    is_trending: Optional[bool] = Field(False, description="Whether article is trending")
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "title": "Major Technology Companies Report Record Q4 Earnings",
                "source": "Reuters",
                "category": "Technology",
                "summary": "Leading tech giants have announced better-than-expected quarterly results...",
                "timestamp": "2 min ago",
                "credibility_score": 94,
                "sentiment": "positive",
                "is_breaking": True,
                "is_trending": False,
                "image_url": "https://example.com/image.jpg",
                "article_url": "https://example.com/article"
            }
        }


# ============================================================================
# Verification Schemas
# ============================================================================

class VerificationRequest(BaseModel):
    """
    Verification request schema
    
    Used when user submits URL or text for verification.
    """
    type: Literal["url", "text"] = Field(..., description="Input type: URL or text")
    content: str = Field(..., min_length=1, description="URL string or text content to verify")

    @model_validator(mode='after')
    def validate_url_content(self):
        """Validate URL format if type is url"""
        if self.type == 'url':
            if not self.content.startswith(('http://', 'https://')):
                raise ValueError('URL must start with http:// or https://')
        return self

    class Config:
        json_schema_extra = {
            "example": {
                "type": "url",
                "content": "https://example.com/news-article"
            }
        }


class VerificationFactor(BaseModel):
    """
    Verification factor schema
    
    Represents a single analysis factor in verification result.
    Matches frontend interface: {name: string, status: "pass" | "warning" | "fail", detail: string}
    """
    name: str = Field(..., min_length=1, description="Factor name (e.g., 'Source Reputation')")
    status: Literal["pass", "warning", "fail"] = Field(..., description="Factor status")
    detail: str = Field(..., min_length=1, description="Detailed explanation of the factor")

    class Config:
        json_schema_extra = {
            "example": {
                "name": "Source Reputation",
                "status": "pass",
                "detail": "Source is a well-established news organization with high credibility."
            }
        }


class VerificationSource(BaseModel):
    """
    Cross-reference source schema
    
    Represents a source found during cross-reference verification.
    Matches frontend interface: {name: string, url: string, match: number}
    """
    name: str = Field(..., min_length=1, description="Source name")
    url: str = Field(..., description="Source URL")
    match: int = Field(..., ge=0, le=100, description="Match score (0-100)")

    @field_validator('url')
    @classmethod
    def validate_url(cls, v):
        """Validate URL format"""
        if not v.startswith(('http://', 'https://')):
            raise ValueError('URL must start with http:// or https://')
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "name": "Reuters",
                "url": "https://reuters.com/article",
                "match": 87
            }
        }


class VerificationResult(BaseModel):
    """
    Verification result schema matching frontend NewsVerifier interface
    
    Complete verification result returned to frontend.
    Matches TypeScript interface:
    - score: number (0-100)
    - verdict: "credible" | "suspicious" | "fake"
    - confidence: number (0-100)
    - factors: Array<{name, status, detail}>
    - sources: Array<{name, url, match}>
    - summary: string
    """
    score: int = Field(..., ge=0, le=100, description="Overall credibility score (0-100)")
    verdict: Literal["credible", "suspicious", "fake"] = Field(..., description="Verification verdict")
    confidence: int = Field(..., ge=0, le=100, description="Confidence level (0-100)")
    factors: List[VerificationFactor] = Field(..., min_items=1, description="Analysis factors")
    sources: List[VerificationSource] = Field(default_factory=list, description="Cross-reference sources")
    summary: str = Field(..., min_length=1, description="Summary of verification analysis")

    class Config:
        json_schema_extra = {
            "example": {
                "score": 85,
                "verdict": "credible",
                "confidence": 87,
                "factors": [
                    {
                        "name": "Source Reputation",
                        "status": "pass",
                        "detail": "Source is reputable"
                    }
                ],
                "sources": [
                    {
                        "name": "Reuters",
                        "url": "https://reuters.com/article",
                        "match": 87
                    }
                ],
                "summary": "Article appears credible based on source reputation and fact-checking."
            }
        }


# ============================================================================
# Analytics Schemas - Stats Cards
# ============================================================================

class StatsCard(BaseModel):
    """
    Stats card schema matching frontend StatsCards component
    
    Represents a single statistics card in the dashboard.
    Matches frontend structure: {label: string, value: string, change: string, trend: "up" | "down"}
    """
    label: str = Field(..., min_length=1, description="Stat label (e.g., 'Total Articles Analyzed')")
    value: str = Field(..., min_length=1, description="Stat value (e.g., '12,847')")
    change: str = Field(..., description="Change percentage (e.g., '+12.5%', '-3.1%')")
    trend: Literal["up", "down"] = Field(..., description="Trend direction")

    @field_validator('change')
    @classmethod
    def validate_change_format(cls, v):
        """Validate change format contains +/- and %"""
        if not ('+' in v or '-' in v) and '%' not in v:
            raise ValueError('Change must be in format like "+12.5%" or "-3.1%"')
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "label": "Total Articles Analyzed",
                "value": "12,847",
                "change": "+12.5%",
                "trend": "up"
            }
        }


class StatsCardsResponse(BaseModel):
    """
    Response schema for stats cards endpoint
    
    Returns array of stats cards for dashboard display.
    """
    stats: List[StatsCard] = Field(..., min_items=1, max_items=10, description="Array of statistics cards")


# ============================================================================
# Analytics Schemas - Trend Chart
# ============================================================================

class TrendDataPoint(BaseModel):
    """
    Trend chart data point schema matching frontend TrendChart component
    
    Represents a single data point in the trend chart.
    Matches frontend structure: {time: string, credible: number, fake: number, neutral: number}
    """
    time: str = Field(..., description="Time label (e.g., '00:00', '12:00', 'Now')")
    credible: int = Field(..., ge=0, description="Number of credible articles")
    fake: int = Field(..., ge=0, description="Number of fake articles")
    neutral: int = Field(..., ge=0, description="Number of neutral articles")

    class Config:
        json_schema_extra = {
            "example": {
                "time": "12:00",
                "credible": 780,
                "fake": 95,
                "neutral": 340
            }
        }


class TrendChartResponse(BaseModel):
    """
    Response schema for trend chart endpoint
    
    Returns array of trend data points for chart visualization.
    """
    data: List[TrendDataPoint] = Field(..., min_items=1, description="Trend chart data points")


# ============================================================================
# Analytics Schemas - Category Distribution
# ============================================================================

class CategoryData(BaseModel):
    """
    Category distribution data schema matching frontend CategoryDistribution component
    
    Represents a single category in the distribution chart.
    Matches frontend structure: {name: string, value: number, color: string}
    """
    name: str = Field(..., min_length=1, description="Category name (e.g., 'Technology', 'Politics')")
    value: int = Field(..., ge=0, description="Percentage value (0-100)")
    color: Optional[str] = Field(None, description="Color code (e.g., 'hsl(187, 100%, 50%)')")

    @field_validator('value')
    @classmethod
    def validate_percentage(cls, v):
        """Validate value is within percentage range"""
        if v > 100:
            raise ValueError('Value must be between 0 and 100 (percentage)')
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "name": "Technology",
                "value": 28,
                "color": "hsl(187, 100%, 50%)"
            }
        }


class CategoryDistributionResponse(BaseModel):
    """
    Response schema for category distribution endpoint
    
    Returns array of category data for pie chart visualization.
    """
    categories: List[CategoryData] = Field(..., min_items=1, description="Category distribution data")


# ============================================================================
# Analytics Schemas - Sentiment Analysis
# ============================================================================

class SentimentTopicData(BaseModel):
    """
    Sentiment data for a specific topic
    
    Used in topic breakdown chart.
    """
    topic: str = Field(..., min_length=1, description="Topic name")
    positive: int = Field(..., ge=0, description="Positive sentiment count/percentage")
    neutral: int = Field(..., ge=0, description="Neutral sentiment count/percentage")
    negative: int = Field(..., ge=0, description="Negative sentiment count/percentage")


class SentimentData(BaseModel):
    """
    Overall sentiment analysis data matching frontend SentimentAnalysis component
    
    Represents overall sentiment statistics.
    Matches frontend structure: {positive: number, neutral: number, negative: number, trend: "up" | "down", change: string}
    """
    positive: int = Field(..., ge=0, le=100, description="Positive sentiment percentage (0-100)")
    neutral: int = Field(..., ge=0, le=100, description="Neutral sentiment percentage (0-100)")
    negative: int = Field(..., ge=0, le=100, description="Negative sentiment percentage (0-100)")
    trend: Literal["up", "down"] = Field(..., description="Overall trend direction")
    change: str = Field(..., description="Change percentage (e.g., '+3.2%')")

    @field_validator('positive', 'neutral', 'negative')
    @classmethod
    def validate_percentages(cls, v):
        """Validate percentages are within valid range"""
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "positive": 42,
                "neutral": 31,
                "negative": 27,
                "trend": "up",
                "change": "+3.2%"
            }
        }


class SentimentAnalysisResponse(BaseModel):
    """
    Response schema for sentiment analysis endpoint
    
    Returns overall sentiment and topic breakdown.
    """
    overall: SentimentData = Field(..., description="Overall sentiment statistics")
    topics: List[SentimentTopicData] = Field(default_factory=list, description="Sentiment by topic breakdown")


# ============================================================================
# Analytics Schemas - Trending Topics
# ============================================================================

class TrendingTopic(BaseModel):
    """
    Trending topic schema matching frontend TrendingTopics component
    
    Represents a single trending topic.
    Matches frontend structure:
    - id: number
    - name: string
    - mentions: number
    - change: string
    - sentiment: "positive" | "neutral" | "negative"
    - isHot: boolean
    """
    id: int = Field(..., ge=1, description="Unique topic identifier")
    name: str = Field(..., min_length=1, description="Topic name")
    mentions: int = Field(..., ge=0, description="Number of mentions")
    change: str = Field(..., description="Change percentage (e.g., '+234%')")
    sentiment: Literal["positive", "neutral", "negative"] = Field(..., description="Overall topic sentiment")
    is_hot: bool = Field(False, description="Whether topic is hot/trending")

    class Config:
        json_schema_extra = {
            "example": {
                "id": 1,
                "name": "AI Regulation",
                "mentions": 2847,
                "change": "+234%",
                "sentiment": "neutral",
                "is_hot": True
            }
        }


class TrendingTopicsResponse(BaseModel):
    """
    Response schema for trending topics endpoint
    
    Returns array of trending topics.
    """
    topics: List[TrendingTopic] = Field(..., min_items=1, description="List of trending topics")


# ============================================================================
# Breaking News Schemas
# ============================================================================

class BreakingNews(BaseModel):
    """
    Breaking news schema matching frontend BreakingNewsPriority component
    
    Represents a single breaking news article.
    Matches frontend structure:
    - id: number
    - title: string
    - priority: "critical" | "high" | "medium"
    - time: string (relative time)
    - source: string
    - credibility: number (0-100)
    """
    id: int = Field(..., ge=1, description="Unique breaking news identifier")
    title: str = Field(..., min_length=1, max_length=500, description="Breaking news title")
    priority: Literal["critical", "high", "medium"] = Field(..., description="Priority level")
    time: str = Field(..., description="Relative time string (e.g., '2 min ago', '15 min ago')")
    source: str = Field(..., min_length=1, max_length=255, description="News source")
    credibility: int = Field(..., ge=0, le=100, description="Credibility score (0-100)")

    class Config:
        json_schema_extra = {
            "example": {
                "id": 1,
                "title": "Major Cybersecurity Breach Affects Multiple Government Agencies",
                "priority": "critical",
                "time": "2 min ago",
                "source": "Reuters",
                "credibility": 94
            }
        }


class BreakingNewsResponse(BaseModel):
    """
    Response schema for breaking news endpoint
    
    Returns array of breaking news articles prioritized by urgency.
    """
    breaking_news: List[BreakingNews] = Field(..., description="List of breaking news articles")

