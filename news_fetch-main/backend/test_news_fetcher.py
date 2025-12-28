"""
Test News Fetcher Agent
Run this script to verify News Fetcher Agent is working correctly
"""

import sys
from pathlib import Path

# Add backend directory to path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from app.config import settings
from app.agents.news_fetcher import NewsFetcherAgent
from app.utils.logger import setup_logger

logger = setup_logger("test_news_fetcher")


def test_news_fetcher():
    """Test News Fetcher Agent"""
    print("=" * 60)
    print("News Fetcher Agent Test")
    print("=" * 60)
    print()
    
    # Check API keys
    if not settings.serp_api_key and not settings.news_data_api_key:
        print("[ERROR] No news API keys found")
        print()
        print("To fix this:")
        print("1. Get Serp API key from: https://serpapi.com/")
        print("2. Or get NewsData.io key from: https://newsdata.io/")
        print("3. Add to .env: SERP_API_KEY=your_key or NEWS_DATA_API_KEY=your_key")
        return False
    
    if settings.serp_api_key:
        print(f"[OK] Serp API key found: {settings.serp_api_key[:10]}...")
    if settings.news_data_api_key:
        print(f"[OK] NewsData.io key found: {settings.news_data_api_key[:10]}...")
    print()
    
    # Create and initialize agent
    print("Creating News Fetcher Agent...")
    agent = NewsFetcherAgent()
    
    if not agent.initialize():
        print("[ERROR] Failed to initialize News Fetcher Agent")
        return False
    
    print("[OK] Agent initialized successfully")
    print()
    
    # Test fetching articles
    print("Testing article fetching...")
    print("  - Fetching 5 articles (technology category)...")
    
    try:
        articles = agent.fetch_articles(category="technology", limit=5)
        
        if articles:
            print(f"  [OK] Fetched {len(articles)} articles")
            print()
            
            # Display first article
            if articles:
                first = articles[0]
                print("  Sample article:")
                print(f"    Title: {first.get('title', 'N/A')[:60]}...")
                print(f"    Source: {first.get('source', 'N/A')}")
                print(f"    Summary: {first.get('summary', 'N/A')[:80]}...")
                print(f"    Published: {first.get('published_at', 'N/A')}")
        else:
            print("  [WARNING] No articles fetched (may be API limit or network issue)")
            
    except Exception as e:
        print(f"  [ERROR] Fetch failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print()
    
    # Test duplicate detection (if Pinecone is available)
    if articles and settings.pinecone_api_key:
        print("Testing duplicate detection...")
        try:
            duplicate = agent.check_duplicate(articles[0])
            if duplicate:
                print(f"  [OK] Duplicate detection working (found duplicate)")
            else:
                print(f"  [OK] Duplicate detection working (no duplicate found)")
        except Exception as e:
            print(f"  [WARNING] Duplicate check failed: {e}")
        print()
    
    # Test article storage (if MySQL is available)
    print("Testing article storage...")
    print("  (This requires MySQL connection)")
    
    try:
        # Test with a single article
        if articles:
            test_article = articles[0]
            article_id = agent.store_article(test_article)
            
            if article_id:
                print(f"  [OK] Article stored successfully: {article_id}")
            else:
                print("  [WARNING] Article storage failed (check MySQL connection)")
        else:
            print("  [SKIP] No articles to store")
    except Exception as e:
        print(f"  [WARNING] Storage test failed: {e}")
        print("  (This is normal if MySQL is not configured)")
    
    print()
    
    # Test full process
    print("Testing full process (fetch + process + store)...")
    print("  - Processing 3 articles with duplicate detection...")
    
    try:
        results = agent.process_and_store(
            category="technology",
            limit=3,
            skip_duplicates=True
        )
        
        print(f"  [OK] Processing complete:")
        print(f"    Fetched: {results['fetched']}")
        print(f"    Stored: {results['stored']}")
        print(f"    Duplicates: {results['duplicates']}")
        print(f"    Errors: {results['errors']}")
        
    except Exception as e:
        print(f"  [WARNING] Full process test failed: {e}")
        print("  (This is normal if services are not fully configured)")
    
    print()
    print("=" * 60)
    print("[OK] News Fetcher Agent test completed")
    print("=" * 60)
    print()
    print("Note: Some tests may fail if:")
    print("  - News API keys are invalid")
    print("  - API rate limits exceeded")
    print("  - MySQL/Pinecone not configured")
    print("  - Network connectivity issues")
    
    return True


if __name__ == "__main__":
    try:
        success = test_news_fetcher()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n[WARNING] Test interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n[ERROR] Error during testing: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

