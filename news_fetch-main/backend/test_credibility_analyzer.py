"""
Test Credibility Analyzer Agent
Run this script to verify Credibility Analyzer Agent is working correctly
"""

import sys
import json
from pathlib import Path

# Fix Windows encoding issues
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Add backend directory to path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from app.config import settings
from app.agents.credibility_analyzer import CredibilityAnalyzerAgent
from app.utils.logger import setup_logger
from app.services import openrouter_client, embedding_service, pinecone_service

logger = setup_logger("test_credibility")


def test_credibility_analyzer():
    """Test Credibility Analyzer Agent"""
    print("=" * 60)
    print("Credibility Analyzer Agent Test")
    print("=" * 60)
    print()
    
    # Check OpenRouter API key
    if not settings.openrouter_api_key:
        print("[ERROR] OPENROUTER_API_KEY not found")
        print("Add OPENROUTER_API_KEY to your .env file")
        return False
    
    print(f"[OK] OpenRouter API key found: {settings.openrouter_api_key[:10]}...")
    print()
    
    # Initialize services
    print("Initializing services...")
    if not openrouter_client.initialize():
        print("[WARNING] OpenRouter initialization failed - some features may not work")
    else:
        print("[OK] OpenRouter initialized")
    
    embedding_service.initialize()
    print("[OK] Embedding service initialized")
    
    if pinecone_service.initialize():
        print("[OK] Pinecone initialized")
    else:
        print("[WARNING] Pinecone not initialized - cross-reference checks may not work")
    print()
    
    # Create and initialize agent
    print("Creating Credibility Analyzer Agent...")
    agent = CredibilityAnalyzerAgent()
    
    if not agent.initialize():
        print("[ERROR] Failed to initialize agent")
        return False
    
    print("[OK] Agent initialized successfully")
    print()
    
    # Test article for analysis
    test_article = {
        "title": "Major Tech Company Announces Breakthrough in AI Technology",
        "content": "A leading technology company has announced a significant breakthrough in artificial intelligence research. The new AI model demonstrates improved performance across multiple benchmarks. Industry experts have praised the development as a major step forward. The technology is expected to be available to developers next year.",
        "source": "Reuters",
        "author": "John Smith",
        "article_url": "https://reuters.com/tech/ai-breakthrough",
        "summary": "Tech company announces AI breakthrough"
    }
    
    print("Testing credibility analysis...")
    print(f"  Article: {test_article['title']}")
    print(f"  Source: {test_article['source']}")
    print()
    
    try:
        # Analyze credibility
        result = agent.analyze_credibility(test_article)
        
        print("=" * 60)
        print("CREDIBILITY ANALYSIS RESULT")
        print("=" * 60)
        print()
        
        # Display score and verdict
        print(f"Overall Credibility Score: {result['score']}/100")
        print(f"Verdict: {result['verdict'].upper()}")
        print(f"Confidence: {result['confidence']}%")
        print()
        
        # Display factors
        print("Detailed Factors:")
        print("-" * 60)
        for factor in result['factors']:
            status_symbol = "✓" if factor['status'] == 'pass' else "⚠" if factor['status'] == 'warning' else "✗"
            print(f"{status_symbol} {factor['name']}")
            print(f"   Score: {factor['score']:.1f}/{factor['max_score']} ({factor['percentage']:.1f}%)")
            print(f"   Status: {factor['status'].upper()}")
            print(f"   Detail: {factor['detail'][:100]}...")
            print()
        
        # Display cross-reference sources
        if result.get('sources'):
            print("Cross-Reference Sources:")
            print("-" * 60)
            for source in result['sources']:
                print(f"  - {source['name']}")
                print(f"    Match: {source['match']}%")
                if source.get('url'):
                    print(f"    URL: {source['url'][:60]}...")
                print()
        
        # Display summary
        print("Summary:")
        print("-" * 60)
        print(result['summary'])
        print()
        
        # Show JSON output format
        print("=" * 60)
        print("OUTPUT FORMAT (JSON)")
        print("=" * 60)
        print(json.dumps(result, indent=2, default=str))
        print()
        
        print("[OK] Credibility analysis completed successfully!")
        return True
        
    except Exception as e:
        print(f"[ERROR] Analysis failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_with_real_article():
    """Test with a real article from database"""
    print("\n" + "=" * 60)
    print("Testing with Real Article from Database")
    print("=" * 60)
    print()
    
    try:
        from app.database.connection import get_db
        from app.database.models import Article as ArticleModel
        
        agent = CredibilityAnalyzerAgent()
        agent.initialize()
        
        # Get a real article from database
        with get_db() as db:
            article = db.query(ArticleModel).first()
            
            if not article:
                print("[WARNING] No articles in database. Fetch some articles first.")
                return False
            
            print(f"Analyzing article: {article.title[:60]}...")
            print(f"Source: {article.source}")
            print()
            
            # Convert to dictionary
            article_dict = {
                "title": article.title,
                "content": article.content or article.summary or "",
                "source": article.source,
                "author": article.author,
                "article_url": article.article_url,
                "summary": article.summary
            }
            
            # Analyze
            result = agent.analyze_credibility(article_dict, article_id=article.id)
            
            # Update article in database
            agent.update_article_credibility(article.id, result)
            
            print(f"[OK] Analysis complete. Score: {result['score']}/100")
            print(f"[OK] Article updated in database")
            
            return True
            
    except Exception as e:
        print(f"[WARNING] Real article test failed: {e}")
        print("(This is normal if database is not configured)")
        return True


if __name__ == "__main__":
    try:
        success = test_credibility_analyzer()
        
        # Test with real article if available
        test_with_real_article()
        
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n[WARNING] Test interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n[ERROR] Error during testing: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

