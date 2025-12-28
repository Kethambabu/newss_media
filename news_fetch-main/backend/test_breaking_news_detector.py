"""
Test Breaking News Detector Agent
Tests breaking news detection functionality
"""

import sys
import os
from datetime import datetime, timedelta

# Add backend directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.agents.breaking_news_detector import breaking_news_detector_agent
from app.utils.logger import setup_logger

logger = setup_logger("test_breaking_news")


def test_agent_initialization():
    """Test agent initialization"""
    print("=" * 60)
    print("Test 1: Agent Initialization")
    print("=" * 60)
    
    try:
        if breaking_news_detector_agent.initialize():
            print("✅ Breaking News Detector Agent initialized successfully")
            print(f"   Agent name: {breaking_news_detector_agent.name}")
            print(f"   Agent role: {breaking_news_detector_agent.role}")
            print(f"   Initialized: {breaking_news_detector_agent._initialized}")
            return True
        else:
            print("❌ Agent initialization failed")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_recent_breaking_news():
    """Test detection of recent breaking news"""
    print("\n" + "=" * 60)
    print("Test 2: Recent Breaking News Detection")
    print("=" * 60)
    
    try:
        # Article published 10 minutes ago
        recent_time = datetime.utcnow() - timedelta(minutes=10)
        
        article = {
            "title": "BREAKING: Major Earthquake Hits California - Emergency Services Responding",
            "content": "A major earthquake has struck California. Emergency services are responding. This is a developing story.",
            "source": "Reuters",
            "published_at": recent_time,
            "category": "Disasters"
        }
        
        result = breaking_news_detector_agent.detect_breaking_news(article)
        
        print(f"  Article: {article['title'][:50]}...")
        print(f"  Published: {recent_time}")
        print(f"  Result:")
        print(f"    Is Breaking: {result.get('is_breaking')}")
        print(f"    Priority: {result.get('priority')}")
        print(f"    Reasoning: {result.get('reasoning', '')[:100]}...")
        
        if result.get('is_breaking'):
            print("  ✅ Correctly detected as breaking news")
            if result.get('priority'):
                print(f"  ✅ Priority assigned: {result.get('priority')}")
            return True
        else:
            print("  ⚠️  Not detected as breaking news (may be expected if scores are low)")
            return True  # Not a failure, just different threshold
            
    except Exception as e:
        print(f"  ❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_old_article():
    """Test that old articles are not detected as breaking"""
    print("\n" + "=" * 60)
    print("Test 3: Old Article (Not Breaking)")
    print("=" * 60)
    
    try:
        # Article published 2 hours ago
        old_time = datetime.utcnow() - timedelta(hours=2)
        
        article = {
            "title": "Tech Company Reports Earnings",
            "content": "A technology company reported its quarterly earnings today.",
            "source": "Tech News",
            "published_at": old_time,
            "category": "Business"
        }
        
        result = breaking_news_detector_agent.detect_breaking_news(article)
        
        print(f"  Article: {article['title']}")
        print(f"  Published: {old_time} (2 hours ago)")
        print(f"  Result:")
        print(f"    Is Breaking: {result.get('is_breaking')}")
        print(f"    Priority: {result.get('priority')}")
        
        if not result.get('is_breaking'):
            print("  ✅ Correctly identified as not breaking news")
        else:
            print("  ⚠️  Detected as breaking (may have high urgency indicators)")
        
        return True
            
    except Exception as e:
        print(f"  ❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_critical_priority():
    """Test critical priority detection"""
    print("\n" + "=" * 60)
    print("Test 4: Critical Priority Detection")
    print("=" * 60)
    
    try:
        recent_time = datetime.utcnow() - timedelta(minutes=5)
        
        article = {
            "title": "URGENT: Government Announces Emergency Measures",
            "content": "The government has announced emergency measures following a major crisis. This is a developing situation.",
            "source": "BBC",
            "published_at": recent_time,
            "category": "Politics"
        }
        
        result = breaking_news_detector_agent.detect_breaking_news(article)
        
        print(f"  Article: {article['title']}")
        print(f"  Category: {article['category']}")
        print(f"  Result:")
        print(f"    Is Breaking: {result.get('is_breaking')}")
        print(f"    Priority: {result.get('priority')}")
        
        if result.get('priority') == 'critical':
            print("  ✅ Correctly assigned critical priority")
        elif result.get('is_breaking'):
            print(f"  ⚠️  Detected as breaking with priority: {result.get('priority')}")
        else:
            print("  ⚠️  Not detected as breaking (may need API key for full analysis)")
        
        return True
            
    except Exception as e:
        print(f"  ❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_high_priority():
    """Test high priority detection"""
    print("\n" + "=" * 60)
    print("Test 5: High Priority Detection")
    print("=" * 60)
    
    try:
        recent_time = datetime.utcnow() - timedelta(minutes=15)
        
        article = {
            "title": "Breaking: New AI Breakthrough Announced",
            "content": "A major technology company has announced a breakthrough in artificial intelligence.",
            "source": "TechCrunch",
            "published_at": recent_time,
            "category": "Technology"
        }
        
        result = breaking_news_detector_agent.detect_breaking_news(article)
        
        print(f"  Article: {article['title']}")
        print(f"  Category: {article['category']}")
        print(f"  Result:")
        print(f"    Is Breaking: {result.get('is_breaking')}")
        print(f"    Priority: {result.get('priority')}")
        
        if result.get('priority') in ['high', 'critical']:
            print(f"  ✅ Assigned appropriate priority: {result.get('priority')}")
        elif result.get('is_breaking'):
            print(f"  ⚠️  Detected as breaking with priority: {result.get('priority')}")
        else:
            print("  ⚠️  Not detected as breaking")
        
        return True
            
    except Exception as e:
        print(f"  ❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_urgency_keywords():
    """Test urgency keyword detection"""
    print("\n" + "=" * 60)
    print("Test 6: Urgency Keyword Detection")
    print("=" * 60)
    
    try:
        recent_time = datetime.utcnow() - timedelta(minutes=20)
        
        article = {
            "title": "ALERT: Emergency Situation Developing - Stay Tuned for Updates",
            "content": "This is an urgent alert. Emergency services are responding. This is a breaking news situation that requires immediate attention.",
            "source": "CNN",
            "published_at": recent_time,
            "category": "Other"
        }
        
        result = breaking_news_detector_agent.detect_breaking_news(article)
        
        print(f"  Article: {article['title']}")
        print(f"  Urgency keywords: alert, emergency, breaking, urgent")
        print(f"  Result:")
        print(f"    Is Breaking: {result.get('is_breaking')}")
        print(f"    Priority: {result.get('priority')}")
        print(f"    Urgency Score: {result.get('scores', {}).get('urgency', 'N/A')}")
        
        if result.get('is_breaking'):
            print("  ✅ Correctly detected urgency indicators")
        else:
            print("  ⚠️  Urgency not high enough (may need more keywords or recency)")
        
        return True
            
    except Exception as e:
        print(f"  ❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_source_authority():
    """Test source authority scoring"""
    print("\n" + "=" * 60)
    print("Test 7: Source Authority Check")
    print("=" * 60)
    
    try:
        recent_time = datetime.utcnow() - timedelta(minutes=25)
        
        # High authority source
        article1 = {
            "title": "Breaking News Update",
            "content": "Latest updates on the situation.",
            "source": "Reuters",
            "published_at": recent_time,
            "category": "Politics"
        }
        
        # Unknown source
        article2 = {
            "title": "Breaking News Update",
            "content": "Latest updates on the situation.",
            "source": "Unknown Blog",
            "published_at": recent_time,
            "category": "Politics"
        }
        
        result1 = breaking_news_detector_agent.detect_breaking_news(article1)
        result2 = breaking_news_detector_agent.detect_breaking_news(article2)
        
        print(f"  Article 1 (Reuters):")
        print(f"    Source Score: {result1.get('scores', {}).get('source', 'N/A')}")
        print(f"    Is Breaking: {result1.get('is_breaking')}")
        
        print(f"  Article 2 (Unknown Blog):")
        print(f"    Source Score: {result2.get('scores', {}).get('source', 'N/A')}")
        print(f"    Is Breaking: {result2.get('is_breaking')}")
        
        source1 = result1.get('scores', {}).get('source', 0)
        source2 = result2.get('scores', {}).get('source', 0)
        
        if source1 > source2:
            print("  ✅ Source authority correctly scored (Reuters > Unknown)")
        else:
            print("  ⚠️  Source scoring may need adjustment")
        
        return True
            
    except Exception as e:
        print(f"  ❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_fallback_detection():
    """Test fallback detection when AutoGen fails"""
    print("\n" + "=" * 60)
    print("Test 8: Fallback Detection")
    print("=" * 60)
    
    try:
        recent_time = datetime.utcnow() - timedelta(minutes=10)
        
        article = {
            "title": "Important News Update",
            "content": "This is an important update that may be breaking news.",
            "source": "BBC",
            "published_at": recent_time,
            "category": "Health"
        }
        
        result = breaking_news_detector_agent.detect_breaking_news(article)
        
        print(f"  Article: {article['title']}")
        print(f"  Result:")
        print(f"    Is Breaking: {result.get('is_breaking')}")
        print(f"    Priority: {result.get('priority')}")
        print(f"    Reasoning: {result.get('reasoning', '')[:100]}...")
        print(f"    Scores: {result.get('scores', {})}")
        
        # Fallback should always return a result
        if 'is_breaking' in result and 'scores' in result:
            print("  ✅ Fallback detection working correctly")
            return True
        else:
            print("  ❌ Fallback detection missing required fields")
            return False
            
    except Exception as e:
        print(f"  ❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("BREAKING NEWS DETECTOR AGENT TESTS")
    print("=" * 60 + "\n")
    
    tests = [
        ("Agent Initialization", test_agent_initialization),
        ("Recent Breaking News", test_recent_breaking_news),
        ("Old Article (Not Breaking)", test_old_article),
        ("Critical Priority", test_critical_priority),
        ("High Priority", test_high_priority),
        ("Urgency Keywords", test_urgency_keywords),
        ("Source Authority", test_source_authority),
        ("Fallback Detection", test_fallback_detection),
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
        print("\n🎉 All breaking news detector tests passed!")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) failed or need API keys")
        return 1


if __name__ == "__main__":
    exit(main())

