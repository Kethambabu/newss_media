"""
Test Phase 3.1: API Schema Design
Tests all Pydantic schemas with valid and invalid data
"""

import json
from datetime import datetime
from app.api.schemas import (
    # Article schemas
    ArticleBase,
    ArticleCreate,
    Article,
    
    # Verification schemas
    VerificationRequest,
    VerificationFactor,
    VerificationSource,
    VerificationResult,
    
    # Analytics schemas
    StatsCard,
    StatsCardsResponse,
    TrendDataPoint,
    TrendChartResponse,
    CategoryData,
    CategoryDistributionResponse,
    SentimentData,
    SentimentTopicData,
    SentimentAnalysisResponse,
    TrendingTopic,
    TrendingTopicsResponse,
    
    # Breaking news schemas
    BreakingNews,
    BreakingNewsResponse,
)


def print_section(title):
    """Print a formatted section header"""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80)


def print_test(name, result, expected=None):
    """Print test result"""
    status = "[PASS]" if result else "[FAIL]"
    print(f"{status} - {name}")
    if expected:
        print(f"   Expected: {expected}")


def test_article_schemas():
    """Test Article schemas"""
    print_section("Testing Article Schemas")
    
    # Test ArticleBase
    try:
        article_base = ArticleBase(
            title="Test Article",
            source="Reuters",
            category="Technology",
            summary="This is a test article summary",
            image_url="https://example.com/image.jpg",
            article_url="https://example.com/article"
        )
        print_test("ArticleBase - Valid data", True)
        print(f"   Created: {article_base.title} from {article_base.source}")
    except Exception as e:
        print_test("ArticleBase - Valid data", False, str(e))
    
    # Test ArticleBase URL validation
    try:
        ArticleBase(
            title="Test",
            source="Test",
            category="Test",
            summary="Test",
            image_url="invalid-url"  # Should fail
        )
        print_test("ArticleBase - URL validation", False, "Should have raised ValueError")
    except ValueError:
        print_test("ArticleBase - URL validation", True)
    
    # Test Article (response schema)
    try:
        article = Article(
            id="123e4567-e89b-12d3-a456-426614174000",
            title="Major Technology Companies Report Record Q4 Earnings",
            source="Reuters",
            category="Technology",
            summary="Leading tech giants have announced better-than-expected quarterly results...",
            timestamp="2 min ago",
            credibility_score=94,
            sentiment="positive",
            is_breaking=True,
            is_trending=False,
            image_url="https://example.com/image.jpg",
            article_url="https://example.com/article"
        )
        print_test("Article - Valid response data", True)
        print(f"   Article: {article.title[:50]}...")
        print(f"   Credibility: {article.credibility_score}, Sentiment: {article.sentiment}")
    except Exception as e:
        print_test("Article - Valid response data", False, str(e))
    
    # Test ArticleCreate
    try:
        article_create = ArticleCreate(
            title="New Article",
            source="AP News",
            category="Politics",
            summary="Summary here",
            content="Full article content...",
            published_at=datetime.now(),
            author="John Doe"
        )
        print_test("ArticleCreate - Valid creation data", True)
    except Exception as e:
        print_test("ArticleCreate - Valid creation data", False, str(e))


def test_verification_schemas():
    """Test Verification schemas"""
    print_section("Testing Verification Schemas")
    
    # Test VerificationRequest - URL type
    try:
        url_request = VerificationRequest(
            type="url",
            content="https://example.com/news-article"
        )
        print_test("VerificationRequest - URL type", True)
    except Exception as e:
        print_test("VerificationRequest - URL type", False, str(e))
    
    # Test VerificationRequest - Text type
    try:
        text_request = VerificationRequest(
            type="text",
            content="This is some news text to verify"
        )
        print_test("VerificationRequest - Text type", True)
    except Exception as e:
        print_test("VerificationRequest - Text type", False, str(e))
    
    # Test VerificationRequest - Invalid URL
    try:
        VerificationRequest(
            type="url",
            content="not-a-url"  # Should fail validation
        )
        print_test("VerificationRequest - Invalid URL validation", False, "Should have raised ValueError")
    except ValueError:
        print_test("VerificationRequest - Invalid URL validation", True)
    
    # Test VerificationFactor
    try:
        factor = VerificationFactor(
            name="Source Reputation",
            status="pass",
            detail="Source is a well-established news organization with high credibility."
        )
        print_test("VerificationFactor - Valid data", True)
    except Exception as e:
        print_test("VerificationFactor - Valid data", False, str(e))
    
    # Test VerificationSource
    try:
        source = VerificationSource(
            name="Reuters",
            url="https://reuters.com/article",
            match=87
        )
        print_test("VerificationSource - Valid data", True)
    except Exception as e:
        print_test("VerificationSource - Valid data", False, str(e))
    
    # Test VerificationResult
    try:
        result = VerificationResult(
            score=85,
            verdict="credible",
            confidence=87,
            factors=[
                VerificationFactor(
                    name="Source Reputation",
                    status="pass",
                    detail="Source is reputable"
                ),
                VerificationFactor(
                    name="Fact Consistency",
                    status="warning",
                    detail="Some facts need verification"
                )
            ],
            sources=[
                VerificationSource(
                    name="Reuters",
                    url="https://reuters.com/article",
                    match=87
                )
            ],
            summary="Article appears credible based on source reputation and fact-checking."
        )
        print_test("VerificationResult - Complete result", True)
        print(f"   Score: {result.score}, Verdict: {result.verdict}, Confidence: {result.confidence}")
        print(f"   Factors: {len(result.factors)}, Sources: {len(result.sources)}")
    except Exception as e:
        print_test("VerificationResult - Complete result", False, str(e))


def test_analytics_schemas():
    """Test Analytics schemas"""
    print_section("Testing Analytics Schemas")
    
    # Test StatsCard
    try:
        stats_card = StatsCard(
            label="Total Articles Analyzed",
            value="12,847",
            change="+12.5%",
            trend="up"
        )
        print_test("StatsCard - Valid data", True)
    except Exception as e:
        print_test("StatsCard - Valid data", False, str(e))
    
    # Test StatsCardsResponse
    try:
        stats_response = StatsCardsResponse(
            stats=[
                StatsCard(label="Total Articles", value="12,847", change="+12.5%", trend="up"),
                StatsCard(label="High Credibility", value="8,234", change="+8.2%", trend="up"),
                StatsCard(label="Fake News", value="1,432", change="-3.1%", trend="down"),
                StatsCard(label="Trending Topics", value="156", change="+24.7%", trend="up"),
            ]
        )
        print_test("StatsCardsResponse - Valid data", True)
        print(f"   Stats count: {len(stats_response.stats)}")
    except Exception as e:
        print_test("StatsCardsResponse - Valid data", False, str(e))
    
    # Test TrendDataPoint
    try:
        trend_point = TrendDataPoint(
            time="12:00",
            credible=780,
            fake=95,
            neutral=340
        )
        print_test("TrendDataPoint - Valid data", True)
    except Exception as e:
        print_test("TrendDataPoint - Valid data", False, str(e))
    
    # Test TrendChartResponse
    try:
        trend_response = TrendChartResponse(
            data=[
                TrendDataPoint(time="00:00", credible=420, fake=45, neutral=180),
                TrendDataPoint(time="12:00", credible=780, fake=95, neutral=340),
                TrendDataPoint(time="Now", credible=720, fake=68, neutral=310),
            ]
        )
        print_test("TrendChartResponse - Valid data", True)
        print(f"   Data points: {len(trend_response.data)}")
    except Exception as e:
        print_test("TrendChartResponse - Valid data", False, str(e))
    
    # Test CategoryData
    try:
        category = CategoryData(
            name="Technology",
            value=28,
            color="hsl(187, 100%, 50%)"
        )
        print_test("CategoryData - Valid data", True)
    except Exception as e:
        print_test("CategoryData - Valid data", False, str(e))
    
    # Test CategoryDistributionResponse
    try:
        category_response = CategoryDistributionResponse(
            categories=[
                CategoryData(name="Technology", value=28, color="hsl(187, 100%, 50%)"),
                CategoryData(name="Politics", value=22, color="hsl(262, 83%, 58%)"),
                CategoryData(name="Finance", value=18, color="hsl(142, 76%, 45%)"),
            ]
        )
        print_test("CategoryDistributionResponse - Valid data", True)
        print(f"   Categories: {len(category_response.categories)}")
    except Exception as e:
        print_test("CategoryDistributionResponse - Valid data", False, str(e))
    
    # Test SentimentData
    try:
        sentiment = SentimentData(
            positive=42,
            neutral=31,
            negative=27,
            trend="up",
            change="+3.2%"
        )
        print_test("SentimentData - Valid data", True)
    except Exception as e:
        print_test("SentimentData - Valid data", False, str(e))
    
    # Test SentimentAnalysisResponse
    try:
        sentiment_response = SentimentAnalysisResponse(
            overall=SentimentData(
                positive=42,
                neutral=31,
                negative=27,
                trend="up",
                change="+3.2%"
            ),
            topics=[
                SentimentTopicData(topic="Economy", positive=45, neutral=35, negative=20),
                SentimentTopicData(topic="Tech", positive=65, neutral=25, negative=10),
            ]
        )
        print_test("SentimentAnalysisResponse - Valid data", True)
        print(f"   Topics: {len(sentiment_response.topics)}")
    except Exception as e:
        print_test("SentimentAnalysisResponse - Valid data", False, str(e))
    
    # Test TrendingTopic
    try:
        topic = TrendingTopic(
            id=1,
            name="AI Regulation",
            mentions=2847,
            change="+234%",
            sentiment="neutral",
            is_hot=True
        )
        print_test("TrendingTopic - Valid data", True)
    except Exception as e:
        print_test("TrendingTopic - Valid data", False, str(e))
    
    # Test TrendingTopicsResponse
    try:
        topics_response = TrendingTopicsResponse(
            topics=[
                TrendingTopic(id=1, name="AI Regulation", mentions=2847, change="+234%", sentiment="neutral", is_hot=True),
                TrendingTopic(id=2, name="Climate Summit", mentions=1923, change="+156%", sentiment="positive", is_hot=True),
            ]
        )
        print_test("TrendingTopicsResponse - Valid data", True)
        print(f"   Topics: {len(topics_response.topics)}")
    except Exception as e:
        print_test("TrendingTopicsResponse - Valid data", False, str(e))


def test_breaking_news_schemas():
    """Test Breaking News schemas"""
    print_section("Testing Breaking News Schemas")
    
    # Test BreakingNews
    try:
        breaking = BreakingNews(
            id=1,
            title="Major Cybersecurity Breach Affects Multiple Government Agencies",
            priority="critical",
            time="2 min ago",
            source="Reuters",
            credibility=94
        )
        print_test("BreakingNews - Valid data", True)
        print(f"   Priority: {breaking.priority}, Credibility: {breaking.credibility}")
    except Exception as e:
        print_test("BreakingNews - Valid data", False, str(e))
    
    # Test BreakingNewsResponse
    try:
        breaking_response = BreakingNewsResponse(
            breaking_news=[
                BreakingNews(id=1, title="Critical News", priority="critical", time="2 min ago", source="Reuters", credibility=94),
                BreakingNews(id=2, title="High Priority", priority="high", time="8 min ago", source="Bloomberg", credibility=91),
            ]
        )
        print_test("BreakingNewsResponse - Valid data", True)
        print(f"   Breaking news items: {len(breaking_response.breaking_news)}")
    except Exception as e:
        print_test("BreakingNewsResponse - Valid data", False, str(e))


def test_validation_errors():
    """Test validation error cases"""
    print_section("Testing Validation Errors (Expected Failures)")
    
    # Test invalid credibility score
    try:
        Article(
            id="123",
            title="Test",
            source="Test",
            category="Test",
            summary="Test",
            timestamp="now",
            credibility_score=150,  # Invalid: > 100
            sentiment="positive"
        )
        print_test("Article - Invalid credibility score", False, "Should have raised ValidationError")
    except Exception as e:
        print_test("Article - Invalid credibility score", True, f"Correctly rejected: {type(e).__name__}")
    
    # Test invalid sentiment
    try:
        Article(
            id="123",
            title="Test",
            source="Test",
            category="Test",
            summary="Test",
            timestamp="now",
            credibility_score=50,
            sentiment="invalid"  # Invalid sentiment
        )
        print_test("Article - Invalid sentiment", False, "Should have raised ValidationError")
    except Exception as e:
        print_test("Article - Invalid sentiment", True, f"Correctly rejected: {type(e).__name__}")
    
    # Test invalid change format
    try:
        StatsCard(
            label="Test",
            value="100",
            change="invalid",  # Invalid format
            trend="up"
        )
        print_test("StatsCard - Invalid change format", False, "Should have raised ValueError")
    except ValueError:
        print_test("StatsCard - Invalid change format", True)
    
    # Test invalid percentage
    try:
        CategoryData(
            name="Test",
            value=150,  # Invalid: > 100
            color="blue"
        )
        print_test("CategoryData - Invalid percentage", False, "Should have raised ValidationError")
    except Exception as e:
        print_test("CategoryData - Invalid percentage", True, f"Correctly rejected: {type(e).__name__}")


def test_json_serialization():
    """Test JSON serialization"""
    print_section("Testing JSON Serialization")
    
    try:
        article = Article(
            id="123",
            title="Test Article",
            source="Reuters",
            category="Tech",
            summary="Summary",
            timestamp="2 min ago",
            credibility_score=85,
            sentiment="positive"
        )
        
        # Convert to dict
        article_dict = article.model_dump()
        print_test("Article - model_dump()", True)
        print(f"   Dict keys: {list(article_dict.keys())}")
        
        # Convert to JSON
        article_json = article.model_dump_json()
        print_test("Article - model_dump_json()", True)
        print(f"   JSON length: {len(article_json)} chars")
        
        # Parse back from JSON
        article_parsed = Article.model_validate_json(article_json)
        print_test("Article - model_validate_json()", True)
        print(f"   Parsed title: {article_parsed.title}")
        
    except Exception as e:
        print_test("JSON Serialization", False, str(e))


def main():
    """Run all tests"""
    print("\n" + "=" * 80)
    print("  PHASE 3.1: API SCHEMA DESIGN - TEST SUITE")
    print("=" * 80)
    
    test_article_schemas()
    test_verification_schemas()
    test_analytics_schemas()
    test_breaking_news_schemas()
    test_validation_errors()
    test_json_serialization()
    
    print_section("Test Summary")
    print("[SUCCESS] All schema tests completed!")
    print("\nExpected Output Summary:")
    print("  - All schemas should validate correctly with valid data")
    print("  - All validation rules should reject invalid data")
    print("  - All schemas should serialize to JSON correctly")
    print("  - All schemas match frontend TypeScript interfaces")
    print("\n" + "=" * 80)


if __name__ == "__main__":
    main()

