"""
Test Sentiment Analyzer Agent
Tests the sentiment analysis functionality
"""

import sys
import os

# Add backend directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.agents.sentiment_analyzer import sentiment_analyzer_agent
from app.utils.logger import setup_logger

logger = setup_logger("test_sentiment")


def test_sentiment_analyzer_initialization():
    """Test sentiment analyzer initialization"""
    print("=" * 60)
    print("Test 1: Sentiment Analyzer Initialization")
    print("=" * 60)
    
    try:
        if sentiment_analyzer_agent.initialize():
            print("✅ Sentiment Analyzer Agent initialized successfully")
            
            # Check status
            status = sentiment_analyzer_agent.get_status()
            print(f"  - Name: {status['name']}")
            print(f"  - Role: {status['role']}")
            print(f"  - Type: {status['type']}")
            print(f"  - Initialized: {status['initialized']}")
            print(f"  - Model: {status['config']['model']}")
            return True
        else:
            print("❌ Failed to initialize Sentiment Analyzer Agent")
            return False
    except Exception as e:
        print(f"❌ Error during initialization: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_sentiment_analysis():
    """Test sentiment analysis on sample articles"""
    print("\n" + "=" * 60)
    print("Test 2: Sentiment Analysis")
    print("=" * 60)
    
    if not sentiment_analyzer_agent._initialized:
        print("⚠️  Agent not initialized, initializing now...")
        if not sentiment_analyzer_agent.initialize():
            print("❌ Failed to initialize agent")
            return False
    
    # Test cases
    test_articles = [
        {
            "title": "Tech Company Reports Record Earnings",
            "content": "The technology company announced record-breaking earnings this quarter, with profits up 50% from last year. Investors are thrilled with the positive results.",
            "expected_sentiment": "positive"
        },
        {
            "title": "Economic Crisis Worsens",
            "content": "The economic situation continues to deteriorate with unemployment rates reaching new highs. Many families are struggling to make ends meet.",
            "expected_sentiment": "negative"
        },
        {
            "title": "Weather Forecast for Tomorrow",
            "content": "Tomorrow's weather will be partly cloudy with temperatures ranging from 20 to 25 degrees Celsius. No significant changes expected.",
            "expected_sentiment": "neutral"
        }
    ]
    
    results = []
    for i, article in enumerate(test_articles, 1):
        print(f"\n  Test Case {i}: {article['title']}")
        print(f"  Expected: {article['expected_sentiment']}")
        
        try:
            result = sentiment_analyzer_agent.analyze_sentiment(article)
            
            sentiment = result.get("sentiment", "unknown")
            confidence = result.get("confidence", 0)
            reasoning = result.get("reasoning", "")[:100]
            
            print(f"  Result: {sentiment} (confidence: {confidence}%)")
            print(f"  Reasoning: {reasoning}...")
            
            # Check if result matches expected (or is close)
            if sentiment == article['expected_sentiment']:
                print(f"  ✅ Correct sentiment detected")
                results.append(True)
            else:
                print(f"  ⚠️  Sentiment mismatch (got {sentiment}, expected {article['expected_sentiment']})")
                results.append(False)
            
        except Exception as e:
            print(f"  ❌ Error: {e}")
            import traceback
            traceback.print_exc()
            results.append(False)
    
    success_count = sum(results)
    print(f"\n  Results: {success_count}/{len(results)} tests passed")
    
    return success_count == len(results)


def test_mixed_sentiment():
    """Test handling of mixed sentiment"""
    print("\n" + "=" * 60)
    print("Test 3: Mixed Sentiment Handling")
    print("=" * 60)
    
    if not sentiment_analyzer_agent._initialized:
        if not sentiment_analyzer_agent.initialize():
            return False
    
    article = {
        "title": "Mixed News: Gains and Losses",
        "content": "While the company saw significant growth in some areas, other divisions experienced losses. The overall outlook remains uncertain."
    }
    
    try:
        result = sentiment_analyzer_agent.analyze_sentiment(article)
        print(f"  Sentiment: {result.get('sentiment')}")
        print(f"  Confidence: {result.get('confidence')}%")
        print(f"  Indicators: {result.get('indicators', [])}")
        
        # Handle mixed sentiment
        result = sentiment_analyzer_agent.handle_mixed_sentiment(result)
        print(f"\n  After mixed sentiment handling:")
        print(f"  Sentiment: {result.get('sentiment')}")
        print(f"  Confidence: {result.get('confidence')}%")
        
        print("  ✅ Mixed sentiment handling test completed")
        return True
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False


def test_fallback_analysis():
    """Test fallback sentiment analysis"""
    print("\n" + "=" * 60)
    print("Test 4: Fallback Sentiment Analysis")
    print("=" * 60)
    
    article = {
        "title": "Simple Test Article",
        "content": "This is a test article with positive words like success and achievement."
    }
    
    try:
        result = sentiment_analyzer_agent._fallback_sentiment_analysis(
            article["title"],
            article["content"]
        )
        
        print(f"  Sentiment: {result.get('sentiment')}")
        print(f"  Confidence: {result.get('confidence')}%")
        print(f"  Indicators: {result.get('indicators', [])}")
        print(f"  Reasoning: {result.get('reasoning', '')[:100]}")
        
        print("  ✅ Fallback analysis test completed")
        return True
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False


def main():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("SENTIMENT ANALYZER AGENT TESTS")
    print("=" * 60 + "\n")
    
    tests = [
        ("Initialization", test_sentiment_analyzer_initialization),
        ("Sentiment Analysis", test_sentiment_analysis),
        ("Mixed Sentiment", test_mixed_sentiment),
        ("Fallback Analysis", test_fallback_analysis),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n❌ Test '{test_name}' failed with exception: {e}")
            import traceback
            traceback.print_exc()
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"  {test_name}: {status}")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    print(f"\n  Total: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed!")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) failed")
        return 1


if __name__ == "__main__":
    exit(main())

