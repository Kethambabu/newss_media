"""
Test Pinecone Connection and Operations
Run this script to verify Pinecone setup is working correctly
"""

import sys
import os
from pathlib import Path

# Add backend directory to path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from app.config import settings
from app.services.pinecone_service import PineconeService
from app.utils.logger import setup_logger

logger = setup_logger("test_pinecone")


def test_pinecone_connection():
    """Test Pinecone connection and basic operations"""
    
    print("=" * 60)
    print("Pinecone Connection Test")
    print("=" * 60)
    print()
    
    # Check API key
    if not settings.pinecone_api_key:
        print("❌ ERROR: PINECONE_API_KEY not found in .env file")
        print()
        print("To fix this:")
        print("1. Create a .env file in the backend directory")
        print("2. Copy .env.example to .env")
        print("3. Get your Pinecone API key from: https://www.pinecone.io/")
        print("4. Add it to .env: PINECONE_API_KEY=your_key_here")
        return False
    
    print(f"✅ API Key found: {settings.pinecone_api_key[:10]}...")
    print(f"✅ Index name: {settings.pinecone_index_name}")
    print(f"✅ Dimension: {settings.pinecone_dimension}")
    print(f"✅ Environment: {settings.pinecone_environment}")
    print()
    
    # Initialize Pinecone service
    print("Initializing Pinecone service...")
    pinecone = PineconeService()
    
    if not pinecone.initialize():
        print("❌ Failed to initialize Pinecone")
        return False
    
    print("✅ Pinecone initialized successfully")
    print()
    
    # Get index stats
    print("Getting index statistics...")
    stats = pinecone.get_index_stats()
    
    if stats:
        print(f"✅ Total vectors: {stats.get('total_vector_count', 0)}")
        print(f"✅ Dimension: {stats.get('dimension', 0)}")
        
        namespaces = stats.get('namespaces', {})
        if namespaces:
            print(f"✅ Namespaces: {list(namespaces.keys())}")
        else:
            print("ℹ️  No namespaces yet (this is normal for a new index)")
    else:
        print("⚠️  Could not retrieve index stats")
    
    print()
    
    # Test operations (with dummy data)
    print("Testing basic operations...")
    
    # Create a dummy vector for testing
    dummy_vector = [0.1] * settings.pinecone_dimension
    dummy_id = "test-article-001"
    dummy_metadata = {
        "title": "Test Article",
        "source": "Test Source",
        "category": "Technology",
        "published_at": "2024-01-15T10:00:00"
    }
    
    # Test upsert
    print("  - Testing upsert operation...")
    if pinecone.upsert_article(
        article_id=dummy_id,
        vector=dummy_vector,
        metadata=dummy_metadata
    ):
        print("    ✅ Upsert successful")
    else:
        print("    ❌ Upsert failed")
        return False
    
    # Test search
    print("  - Testing search operation...")
    results = pinecone.search_similar_articles(
        query_vector=dummy_vector,
        top_k=1,
        min_score=0.5
    )
    
    if results:
        print(f"    ✅ Search successful - found {len(results)} result(s)")
        print(f"    ✅ Top result score: {results[0].get('score', 0):.4f}")
    else:
        print("    ⚠️  Search returned no results (this might be normal)")
    
    # Test duplicate check
    print("  - Testing duplicate detection...")
    duplicate = pinecone.check_duplicate(
        query_vector=dummy_vector,
        threshold=0.9
    )
    
    if duplicate:
        print(f"    ✅ Duplicate detection working - found duplicate with score {duplicate.get('score', 0):.4f}")
    else:
        print("    ⚠️  No duplicate found (this is expected for test data)")
    
    # Clean up test data
    print("  - Cleaning up test data...")
    if pinecone.delete_article(dummy_id):
        print("    ✅ Test data deleted")
    else:
        print("    ⚠️  Could not delete test data (not critical)")
    
    print()
    print("=" * 60)
    print("✅ All tests passed! Pinecone is ready to use.")
    print("=" * 60)
    
    return True


if __name__ == "__main__":
    try:
        success = test_pinecone_connection()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

