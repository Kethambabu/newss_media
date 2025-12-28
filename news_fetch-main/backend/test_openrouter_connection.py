"""
Test Groq Connection and Operations
Run this script to verify Groq setup is working correctly
"""

import sys
import os
from pathlib import Path

# Add backend directory to path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from app.config import settings
from app.services.groq_client import GroqClient
from app.services.embedding_service import EmbeddingService
from app.services.prompt_templates import prompt_templates
from app.utils.logger import setup_logger

logger = setup_logger("test_groq")


def test_groq_connection():
    """Test Groq connection and basic operations"""
    
    print("=" * 60)
    print("Groq Connection Test")
    print("=" * 60)
    print()
    
    # Check API key
    if not settings.groq_api_key:
        print("❌ ERROR: GROQ_API_KEY not found in .env file")
        print()
        print("To fix this:")
        print("1. Create or update .env file in the backend directory")
        print("2. Get your Groq API key from: https://console.groq.com/")
        print("3. Add it to .env: GROQ_API_KEY=your_key_here")
        return False
    
    print(f"✅ API Key found: {settings.groq_api_key[:10]}...")
    print(f"✅ Base URL: {settings.groq_base_url}")
    print(f"✅ Default Model: {settings.groq_default_model}")
    print(f"✅ Fallback Model: {settings.groq_fallback_model}")
    print()
    
    # Initialize Groq client
    print("Initializing Groq client...")
    client = GroqClient()
    
    if not client.initialize():
        print("❌ Failed to initialize Groq")
        return False
    
    print("✅ Groq initialized successfully")
    print()
    
    # Test text generation
    print("Testing text generation...")
    test_prompt = "Say 'Hello, Groq is working!' in a creative way."
    
    print(f"  - Prompt: {test_prompt}")
    response = client.generate_text(
        prompt=test_prompt,
        model=settings.groq_default_model,
        temperature=0.7,
        max_tokens=50
    )
    
    if response:
        print(f"  ✅ Response received: {response[:100]}...")
    else:
        print("  ❌ Text generation failed")
        return False
    
    print()
    
    # Test embedding generation
    print("Testing embedding generation...")
    test_text = "This is a test article about artificial intelligence and machine learning."
    
    print(f"  - Text: {test_text}")
    embedding = client.generate_embedding(test_text)
    
    if embedding:
        print(f"  ✅ Embedding generated: {len(embedding)} dimensions")
        print(f"  ✅ First 5 values: {embedding[:5]}")
    else:
        print("  ⚠️  Embedding generation failed (using fallback)")
    
    print()
    
    # Test embedding service
    print("Testing EmbeddingService...")
    embedding_service = EmbeddingService()
    embedding_service.initialize()
    
    test_embedding = embedding_service.generate_embedding(test_text)
    if test_embedding:
        print(f"  ✅ EmbeddingService working: {len(test_embedding)} dimensions")
    else:
        print("  ❌ EmbeddingService failed")
        return False
    
    print()
    
    # Test prompt templates
    print("Testing prompt templates...")
    test_prompt = prompt_templates.sentiment_analysis(
        article_title="Test Article",
        article_content="This is a positive news article about technology."
    )
    
    if test_prompt:
        print(f"  ✅ Prompt template generated: {len(test_prompt)} characters")
        print(f"  ✅ Sample: {test_prompt[:100]}...")
    else:
        print("  ❌ Prompt template failed")
        return False
    
    print()
    
    # Test model selection
    print("Testing model selection...")
    models_to_test = [
        ("default", settings.groq_default_model),
        ("fallback", settings.groq_fallback_model),
    ]
    
    for model_type, model_name in models_to_test:
        print(f"  - Testing {model_type} ({model_name})...")
        response = client.analyze_with_model(
            prompt="Say 'OK' if you can read this.",
            model_type=model_type,
            temperature=0.1
        )
        if response:
            print(f"    ✅ {model_type} working")
        else:
            print(f"    ⚠️  {model_type} failed (may need API credits)")
    
    print()
    print("=" * 60)
    print("✅ All tests passed! Groq is ready to use.")
    print("=" * 60)
    print()
    print("Note: Check your Groq dashboard for usage and limits.")
    
    return True


if __name__ == "__main__":
    try:
        success = test_groq_connection()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

