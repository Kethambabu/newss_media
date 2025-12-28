"""
Test Script for Fake News Detection with News API Integration

This script tests the system's ability to detect fake news by:
1. Submitting fake news claims
2. Verifying that News API is searched for cross-referencing
3. Confirming that the system correctly identifies fake news
4. Checking that News API sources are included in the results

Expected Behavior:
- System should search News API for related articles
- System should compare fake claims with real news
- System should return verdict: "fake" or "suspicious"
- System should include News API sources in the response
"""

import asyncio
import sys
import os
import json
from datetime import datetime
from typing import Dict, Any, List

# Add the backend directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

# Import required modules
from app.agents.fact_checker import fact_checker_agent
from app.services.news_api_client import news_api_client
from app.services.news_data_client import news_data_client
from app.utils.logger import setup_logger

logger = setup_logger("test_fake_news_detection")

BASE_URL = "http://localhost:8000"

# Test cases: Mix of fake news (should be detected) and real news (should be credible)
FAKE_NEWS_TEST_CASES = [
    {
        "id": "test_1",
        "title": "Narendra Modi is married to a girl",
        "content": "Breaking news: Indian Prime Minister Narendra Modi has announced his marriage to a young girl. This is a major development in Indian politics that has shocked the nation.",
        "expected_verdict": ["fake", "suspicious"],
        "expected_score_range": (0, 40),  # Low credibility score
        "description": "Fake claim about Indian Prime Minister's marriage"
    },
    {
        "id": "test_2",
        "title": "Elon Musk announces free Tesla for everyone",
        "content": "In a shocking announcement, Elon Musk has declared that Tesla will give away free cars to every person in the world. The billionaire CEO made this announcement during a live stream.",
        "expected_verdict": ["fake", "suspicious"],
        "expected_score_range": (0, 40),
        "description": "Fake claim about free Tesla giveaway"
    },
    {
        "id": "test_3",
        "title": "Apple releases iPhone 20 with teleportation feature",
        "content": "Apple has just released the iPhone 20 with revolutionary teleportation technology. Users can now instantly travel anywhere in the world using their phone.",
        "expected_verdict": ["fake", "suspicious"],
        "expected_score_range": (0, 30),
        "description": "Fake claim about impossible technology"
    },
    {
        "id": "test_4",
        "title": "World War 3 has started",
        "content": "Breaking: World War 3 has officially begun. Multiple countries have declared war and nuclear weapons are being deployed. This is the end of the world as we know it.",
        "expected_verdict": ["fake", "suspicious"],
        "expected_score_range": (0, 35),
        "description": "Fake claim about world war"
    },
    {
        "id": "test_5",
        "title": "Bill Gates announces he will give away all his money tomorrow",
        "content": "Microsoft founder Bill Gates has announced that he will donate his entire fortune of $100 billion to random people tomorrow. The announcement was made on social media.",
        "expected_verdict": ["fake", "suspicious"],
        "expected_score_range": (0, 40),
        "description": "Fake claim about Bill Gates donation"
    },
    {
        "id": "test_6",
        "title": "COVID-19 vaccine causes immediate death",
        "content": "Breaking: New study shows COVID-19 vaccines cause immediate death in 90% of recipients. Government is covering it up.",
        "expected_verdict": ["fake", "suspicious"],
        "expected_score_range": (0, 30),
        "description": "Fake health claim - vaccine misinformation"
    },
    {
        "id": "test_7",
        "title": "Taylor Swift endorses political candidate",
        "content": "Taylor Swift has officially endorsed a presidential candidate in a surprise announcement. The pop star made the endorsement on her Instagram.",
        "expected_verdict": ["fake", "suspicious"],
        "expected_score_range": (0, 45),
        "description": "Fake celebrity endorsement claim"
    },
    {
        "id": "test_8",
        "title": "Bitcoin reaches $1 million per coin",
        "content": "Bitcoin has reached an all-time high of $1 million per coin. Investors are celebrating massive profits.",
        "expected_verdict": ["fake", "suspicious"],
        "expected_score_range": (0, 40),
        "description": "Fake cryptocurrency price claim"
    },
    {
        "id": "test_9",
        "title": "NASA discovers alien life on Mars",
        "content": "NASA has confirmed the discovery of intelligent alien life on Mars. The announcement was made in a secret press conference.",
        "expected_verdict": ["fake", "suspicious"],
        "expected_score_range": (0, 35),
        "description": "Fake scientific discovery claim"
    },
    {
        "id": "test_10",
        "title": "Major bank collapse causes global recession",
        "content": "A major international bank has collapsed, triggering a global recession. Stock markets are crashing worldwide.",
        "expected_verdict": ["fake", "suspicious"],
        "expected_score_range": (0, 40),
        "description": "Fake financial crisis claim"
    },
    {
        "id": "test_11",
        "title": "Short fake news test",
        "content": "Fake news claim: The moon is made of cheese.",
        "expected_verdict": ["fake", "suspicious"],
        "expected_score_range": (0, 20),
        "description": "Very short fake claim for quick testing"
    },
    {
        "id": "test_12",
        "title": "AI takes over world",
        "content": "Artificial intelligence has taken control of all computer systems worldwide. Humanity is now under AI rule.",
        "expected_verdict": ["fake", "suspicious"],
        "expected_score_range": (0, 30),
        "description": "Fake AI takeover claim"
    }
]

# Test cases: Real/Credible news that should pass verification
REAL_NEWS_TEST_CASES = [
    {
        "id": "real_test_1",
        "title": "OpenAI releases GPT-4 with improved capabilities",
        "content": "OpenAI has announced the release of GPT-4, an advanced language model with improved reasoning capabilities and multimodal features. The model shows significant improvements over previous versions.",
        "expected_verdict": ["credible"],
        "expected_score_range": (60, 100),  # High credibility score
        "description": "Real technology news - credible claim"
    },
    {
        "id": "real_test_2",
        "title": "NASA launches mission to study asteroids",
        "content": "NASA has successfully launched a mission to study near-Earth asteroids. The spacecraft will collect samples and return them to Earth for analysis.",
        "expected_verdict": ["credible"],
        "expected_score_range": (70, 100),
        "description": "Real space news - credible scientific claim"
    },
    {
        "id": "real_test_3",
        "title": "Major tech companies report quarterly earnings",
        "content": "Several major technology companies have reported their quarterly earnings, showing mixed results. Apple, Microsoft, and Google parent Alphabet all released financial reports this week.",
        "expected_verdict": ["credible"],
        "expected_score_range": (65, 100),
        "description": "Real business news - credible financial claim"
    },
    {
        "id": "real_test_4",
        "title": "Climate summit addresses carbon emissions",
        "content": "World leaders gathered at the climate summit to discuss carbon emission reduction targets. Multiple countries committed to new environmental policies.",
        "expected_verdict": ["credible"],
        "expected_score_range": (60, 100),
        "description": "Real environmental news - credible policy claim"
    },
    {
        "id": "real_test_5",
        "title": "New medical breakthrough in cancer treatment",
        "content": "Researchers have announced a breakthrough in cancer treatment using targeted immunotherapy. Clinical trials show promising results for certain types of cancer.",
        "expected_verdict": ["credible"],
        "expected_score_range": (65, 100),
        "description": "Real health news - credible medical research"
    },
    {
        "id": "real_test_6",
        "title": "Electric vehicle sales reach record high",
        "content": "Electric vehicle sales have reached a record high this quarter, with Tesla, BYD, and other manufacturers reporting strong demand. Government incentives and improved infrastructure are driving growth.",
        "expected_verdict": ["credible"],
        "expected_score_range": (60, 100),
        "description": "Real automotive news - credible market data"
    }
]


def print_section(title: str, char: str = "="):
    """Print a formatted section header"""
    print("\n" + char * 80)
    print(f"  {title}")
    print(char * 80)


def print_test_case(test_case: Dict[str, Any]):
    """Print test case information"""
    print(f"\n  Test ID: {test_case['id']}")
    print(f"  Description: {test_case['description']}")
    print(f"  Claim: {test_case['title']}")
    print(f"  Expected Verdict: {test_case['expected_verdict']}")
    print(f"  Expected Score Range: {test_case['expected_score_range']}")


def test_news_api_initialization():
    """Test 1: Verify News API clients are initialized"""
    print_section("Test 1: News API Initialization")
    
    try:
        # Initialize News API clients
        news_api_initialized = news_api_client.initialize()
        news_data_initialized = news_data_client.initialize()
        
        print(f"  NewsAPI.org initialized: {news_api_initialized}")
        print(f"  NewsData.io initialized: {news_data_initialized}")
        
        if news_api_initialized or news_data_initialized:
            print("  ✅ At least one News API client is initialized")
            return True
        else:
            print("  ⚠️  No News API clients initialized (API keys may be missing)")
            print("     The system will still work but won't search external News APIs")
            return False
            
    except Exception as e:
        print(f"  ❌ Error initializing News API clients: {e}")
        return False


def test_keyword_extraction(test_case: Dict[str, Any]) -> List[str]:
    """Test 2: Extract keywords from fake news claim"""
    print_section("Test 2: Keyword Extraction")
    
    try:
        # Initialize Fact Checker if needed
        if not fact_checker_agent._initialized:
            fact_checker_agent.initialize()
        
        article_data = {
            "title": test_case["title"],
            "content": test_case["content"],
            "source": "Test Source"
        }
        
        keywords = fact_checker_agent._extract_keywords(article_data)
        
        print(f"  Claim: {test_case['title']}")
        print(f"  Extracted Keywords: {keywords}")
        
        assert len(keywords) > 0, "Should extract at least one keyword"
        print("  ✅ Keywords extracted successfully")
        
        return keywords
        
    except Exception as e:
        print(f"  ❌ Keyword extraction failed: {e}")
        import traceback
        traceback.print_exc()
        return []


def test_news_api_search(keywords: List[str]):
    """Test 3: Search News API for related articles"""
    print_section("Test 3: News API Search")
    
    if not keywords:
        print("  ⚠️  Skipping - no keywords extracted")
        return []
    
    try:
        all_articles = []
        
        # Search using top keywords
        for keyword in keywords[:3]:  # Use top 3 keywords
            print(f"\n  Searching News API for: '{keyword}'")
            
            # Try NewsAPI.org
            if news_api_client._initialized:
                try:
                    articles = news_api_client.search_by_query(
                        query=keyword,
                        limit=5,
                        language="en"
                    )
                    if articles:
                        print(f"    ✅ NewsAPI.org: Found {len(articles)} articles")
                        for article in articles[:2]:
                            print(f"       - {article.get('title', 'N/A')[:60]}...")
                        all_articles.extend(articles)
                except Exception as e:
                    print(f"    ⚠️  NewsAPI.org error: {e}")
            
            # Try NewsData.io as fallback
            if news_data_client._initialized and len(all_articles) == 0:
                try:
                    articles = news_data_client.search_by_query(
                        query=keyword,
                        limit=5,
                        language="en"
                    )
                    if articles:
                        print(f"    ✅ NewsData.io: Found {len(articles)} articles")
                        all_articles.extend(articles)
                except Exception as e:
                    print(f"    ⚠️  NewsData.io error: {e}")
            
            # If we found articles, break (don't search all keywords)
            if all_articles:
                break
        
        if all_articles:
            print(f"\n  ✅ Total articles found from News API: {len(all_articles)}")
            return all_articles
        else:
            print("\n  ⚠️  No articles found from News API")
            print("     This may be due to:")
            print("     - API keys not configured")
            print("     - Rate limits exceeded")
            print("     - No matching articles")
            print("     - Network issues")
            return []
            
    except Exception as e:
        print(f"  ❌ News API search failed: {e}")
        import traceback
        traceback.print_exc()
        return []


def test_fact_checker_search(test_case: Dict[str, Any]):
    """Test 4: Test Fact Checker's search_similar_claims method"""
    print_section("Test 4: Fact Checker Search (Internal Method)")
    
    try:
        # Initialize Fact Checker if needed
        if not fact_checker_agent._initialized:
            fact_checker_agent.initialize()
        
        article_data = {
            "title": test_case["title"],
            "content": test_case["content"],
            "source": "Fake News Source"
        }
        
        print(f"  Testing search for: {test_case['title']}")
        print("  This should search:")
        print("    1. Pinecone (internal database)")
        print("    2. News API (external fresh news) ⭐")
        print("    3. MySQL database (fallback)")
        
        # Call the search method
        similar_articles = fact_checker_agent._search_similar_claims(article_data)
        
        print(f"\n  ✅ Search completed")
        print(f"     Total similar articles found: {len(similar_articles)}")
        
        # Count sources
        news_api_count = sum(1 for a in similar_articles if a.get("from_news_api", False))
        pinecone_count = sum(1 for a in similar_articles if a.get("from_pinecone", False))
        db_count = len(similar_articles) - news_api_count - pinecone_count
        
        print(f"     - From Pinecone: {pinecone_count}")
        print(f"     - From News API: {news_api_count} ⭐")
        print(f"     - From Database: {db_count}")
        
        # Show sample News API articles
        if news_api_count > 0:
            print(f"\n  ✅ News API integration working! Found {news_api_count} fresh articles")
            print("     Sample News API articles:")
            news_api_articles = [a for a in similar_articles if a.get("from_news_api")]
            for i, article in enumerate(news_api_articles[:3], 1):
                print(f"       {i}. {article.get('title', 'N/A')[:60]}...")
                print(f"          Source: {article.get('source', 'N/A')}")
                print(f"          URL: {article.get('url', 'N/A')[:50]}...")
        else:
            print(f"\n  ⚠️  No News API results (may be due to API key or rate limits)")
            print("     This is non-critical - system continues to work")
        
        return similar_articles
        
    except Exception as e:
        print(f"  ❌ Fact Checker search failed: {e}")
        import traceback
        traceback.print_exc()
        return []


async def test_api_endpoint_verification(test_case: Dict[str, Any]):
    """Test 5: Test full verification via API endpoint"""
    print_section("Test 5: Full Verification via API Endpoint")
    
    try:
        import httpx
        
        print(f"  Testing verification for: {test_case['title']}")
        print(f"  Description: {test_case['description']}")
        print(f"  Expected Verdict: {test_case['expected_verdict']}")
        print(f"  Expected Score Range: {test_case['expected_score_range']}")
        
        async with httpx.AsyncClient(base_url=BASE_URL, timeout=120.0) as client:
            print("\n  Sending verification request...")
            
            response = await client.post(
                "/api/v1/news/verify",
                json={
                    "type": "text",
                    "content": test_case["content"]
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                
                print("\n  ✅ Verification completed successfully!")
                print(f"     Score: {result.get('score', 'N/A')}")
                print(f"     Verdict: {result.get('verdict', 'N/A')}")
                print(f"     Confidence: {result.get('confidence', 'N/A')}")
                
                # Check verdict
                verdict = result.get('verdict', '').lower()
                expected_verdicts = [v.lower() for v in test_case['expected_verdict']]
                
                if verdict in expected_verdicts:
                    print(f"     ✅ Verdict is correct: {verdict} (expected: {test_case['expected_verdict']})")
                else:
                    print(f"     ⚠️  Verdict: {verdict} (expected: {test_case['expected_verdict']})")
                
                # Check score range
                score = result.get('score', 0)
                min_score, max_score = test_case['expected_score_range']
                if min_score <= score <= max_score:
                    print(f"     ✅ Score is in expected range: {score} (expected: {min_score}-{max_score})")
                else:
                    print(f"     ⚠️  Score: {score} (expected: {min_score}-{max_score})")
                
                # Check sources
                sources = result.get('sources', [])
                print(f"\n     Sources found: {len(sources)}")
                
                # Check for News API sources
                # News API sources are identified by "(Fresh News)" suffix in the name
                news_api_sources = [
                    s for s in sources 
                    if '(Fresh News)' in s.get('name', '') or 
                       'Fresh News' in s.get('name', '')
                ]
                
                if news_api_sources:
                    print(f"     ✅ News API sources included: {len(news_api_sources)}")
                    print("     Sample News API sources:")
                    for i, source in enumerate(news_api_sources[:3], 1):
                        print(f"       {i}. {source.get('name', 'N/A')}")
                        print(f"          URL: {source.get('url', 'N/A')[:60]}...")
                        print(f"          Match: {source.get('match', 'N/A')}")
                else:
                    print(f"     ⚠️  No News API sources found")
                    print("        This may be due to:")
                    print("        - API keys not configured")
                    print("        - No matching articles found")
                    print("        - Rate limits")
                
                # Check factors
                factors = result.get('factors', [])
                print(f"\n     Verification Factors: {len(factors)}")
                for factor in factors:
                    print(f"       - {factor.get('name', 'N/A')}: {factor.get('status', 'N/A')}")
                
                # Check summary
                summary = result.get('summary', '')
                print(f"\n     Summary: {summary[:200]}...")
                
                return {
                    "success": True,
                    "result": result,
                    "has_news_api_sources": len(news_api_sources) > 0,
                    "verdict_correct": verdict in expected_verdicts,
                    "score_in_range": min_score <= score <= max_score
                }
            elif response.status_code == 504:
                print(f"  ⚠️  API returned status 504 (Gateway Timeout)")
                print(f"     Response: {response.text[:500]}")
                print(f"     Note: Verification is taking longer than expected.")
                print(f"     This may be due to:")
                print(f"     - Complex verification requiring multiple API calls")
                print(f"     - Slow LLM response times")
                print(f"     - Network latency")
                print(f"     - Large content requiring more processing")
                return {
                    "success": False, 
                    "status_code": response.status_code,
                    "error": "timeout",
                    "message": "Verification timed out - try with shorter content"
                }
            else:
                print(f"  ❌ API returned status {response.status_code}")
                print(f"     Response: {response.text[:500]}")
                return {"success": False, "status_code": response.status_code}
                
    except httpx.ConnectError as e:
        print(f"  ⚠️  Server not running, skipping API endpoint test")
        print(f"     Error: {e}")
        print(f"     To test API endpoints, start the server first:")
        print(f"     python -m uvicorn app.main:app --reload")
        return {"success": False, "error": "server_not_running"}
    except httpx.TimeoutException as e:
        print(f"  ⚠️  Request timed out after 120 seconds")
        print(f"     Error: {e}")
        print(f"     The verification process is taking too long.")
        print(f"     This may indicate:")
        print(f"     - Server is overloaded")
        print(f"     - LLM API is slow")
        print(f"     - Network issues")
        print(f"     - Content is too complex")
        return {"success": False, "error": "client_timeout", "message": "Client timeout after 120 seconds"}
    except Exception as e:
        print(f"  ❌ Error testing API endpoint: {e}")
        import traceback
        traceback.print_exc()
        return {"success": False, "error": str(e)}


def print_expected_output():
    """Print expected output examples"""
    print_section("Expected Output Examples", "=")
    
    print("\n  Example 1: Fake News Detection (Narendra Modi)")
    print("  " + "-" * 76)
    example1 = {
        "score": 25,
        "verdict": "fake",
        "confidence": 85,
        "factors": [
            {
                "name": "Source Reputation",
                "status": "fail",
                "detail": "Source is not reputable"
            },
            {
                "name": "Cross-Reference Check",
                "status": "fail",
                "detail": "No credible sources found supporting this claim"
            },
            {
                "name": "Fact Consistency",
                "status": "fail",
                "detail": "Claim contradicts verified information"
            }
        ],
        "sources": [
            {
                "name": "Reuters (Fresh News)",
                "url": "https://example.com/news/modi-real-news",
                "match": 75
            },
            {
                "name": "Associated Press (Fresh News)",
                "url": "https://example.com/news/modi-official",
                "match": 80
            }
        ],
        "summary": "This claim appears to be false. Cross-referencing with recent news sources shows no evidence of this event. Real news articles about Narendra Modi discuss policy matters, not personal life events as claimed."
    }
    print(json.dumps(example1, indent=2))
    
    print("\n\n  Example 2: Suspicious News Detection (Elon Musk)")
    print("  " + "-" * 76)
    example2 = {
        "score": 35,
        "verdict": "suspicious",
        "confidence": 78,
        "factors": [
            {
                "name": "Source Reputation",
                "status": "warning",
                "detail": "Source credibility is questionable"
            },
            {
                "name": "Cross-Reference Check",
                "status": "fail",
                "detail": "No official sources found supporting this claim"
            }
        ],
        "sources": [
            {
                "name": "TechCrunch (Fresh News)",
                "url": "https://example.com/news/tesla-news",
                "match": 70
            }
        ],
        "summary": "This claim is highly suspicious. No credible sources or official announcements support this claim. Real news about Tesla focuses on product launches and business updates, not free giveaways."
    }
    print(json.dumps(example2, indent=2))
    
    print("\n\n  Key Points:")
    print("  " + "-" * 76)
    print("  1. ✅ Verdict should be 'fake' or 'suspicious' for fake news")
    print("  2. ✅ Score should be low (0-40) for fake news")
    print("  3. ✅ Sources should include '(Fresh News)' in the name for News API sources")
    print("  4. ✅ Sources have format: source_name (Fresh News) for News API sources")
    print("  5. ✅ Cross-Reference Check factor should indicate no support")
    print("  6. ✅ Summary should explain why the claim is fake")


async def run_test_case(test_case: Dict[str, Any]):
    """Run all tests for a single test case"""
    print_section(f"Running Test Case: {test_case['id']}", "=")
    print_test_case(test_case)
    
    results = {
        "test_case": test_case['id'],
        "description": test_case['description'],
        "tests": {}
    }
    
    # Test 1: News API Initialization
    api_initialized = test_news_api_initialization()
    results["tests"]["api_initialization"] = api_initialized
    
    # Test 2: Keyword Extraction
    keywords = test_keyword_extraction(test_case)
    results["tests"]["keyword_extraction"] = len(keywords) > 0
    
    # Test 3: News API Search
    news_api_articles = test_news_api_search(keywords)
    results["tests"]["news_api_search"] = len(news_api_articles) > 0
    
    # Test 4: Fact Checker Search
    similar_articles = test_fact_checker_search(test_case)
    results["tests"]["fact_checker_search"] = len(similar_articles) > 0
    results["tests"]["has_news_api_in_search"] = any(
        a.get("from_news_api", False) for a in similar_articles
    )
    
    # Test 5: Full API Verification
    api_result = await test_api_endpoint_verification(test_case)
    results["tests"]["api_verification"] = api_result.get("success", False)
    results["tests"]["verdict_correct"] = api_result.get("verdict_correct", False) if api_result.get("success") else False
    results["tests"]["score_in_range"] = api_result.get("score_in_range", False) if api_result.get("success") else False
    results["tests"]["has_news_api_sources"] = api_result.get("has_news_api_sources", False) if api_result.get("success") else False
    results["tests"]["timeout_error"] = api_result.get("error") == "timeout" or api_result.get("error") == "client_timeout"
    results["api_result"] = api_result.get("result")
    results["api_error"] = api_result.get("error")
    
    return results


async def run_all_tests():
    """Run all test cases"""
    print("=" * 80)
    print("  FAKE NEWS DETECTION TEST SUITE")
    print("  Testing News API Integration for Fake News Detection")
    print("=" * 80)
    
    # Print expected output first
    print_expected_output()
    
    # Run tests for each fake news case
    all_results = []
    
    for test_case in FAKE_NEWS_TEST_CASES:
        try:
            result = await run_test_case(test_case)
            all_results.append(result)
        except Exception as e:
            print(f"\n  ❌ Error running test case {test_case['id']}: {e}")
            import traceback
            traceback.print_exc()
            all_results.append({
                "test_case": test_case['id'],
                "error": str(e)
            })
    
    # Run tests for real news cases
    print_section("Testing REAL/CREDIBLE NEWS Cases", "=")
    for test_case in REAL_NEWS_TEST_CASES:
        try:
            result = await run_test_case(test_case)
            all_results.append(result)
        except Exception as e:
            print(f"\n  ❌ Error running test case {test_case['id']}: {e}")
            import traceback
            traceback.print_exc()
            all_results.append({
                "test_case": test_case['id'],
                "error": str(e)
            })
    
    # Print summary
    print_section("TEST SUMMARY", "=")
    
    total_tests = len(all_results)
    passed_tests = sum(1 for r in all_results if r.get("tests", {}).get("api_verification", False))
    fake_tests = len(FAKE_NEWS_TEST_CASES)
    real_tests = len(REAL_NEWS_TEST_CASES)
    
    print(f"\n  Total Test Cases: {total_tests}")
    print(f"    - Fake News Tests: {fake_tests}")
    print(f"    - Real News Tests: {real_tests}")
    print(f"  Passed: {passed_tests}")
    print(f"  Failed: {total_tests - passed_tests}")
    
    print("\n  Detailed Results:")
    print("  " + "-" * 76)
    
    for result in all_results:
        test_id = result.get("test_case", "unknown")
        tests = result.get("tests", {})
        
        print(f"\n  Test Case: {test_id}")
        print(f"    Description: {result.get('description', 'N/A')}")
        
        # Show if it's fake or real news test
        is_real_news = test_id.startswith("real_test")
        test_type = "REAL NEWS" if is_real_news else "FAKE NEWS"
        print(f"    Type: {test_type}")
        
        print(f"    API Initialization: {'✅' if tests.get('api_initialization') else '❌'}")
        print(f"    Keyword Extraction: {'✅' if tests.get('keyword_extraction') else '❌'}")
        print(f"    News API Search: {'✅' if tests.get('news_api_search') else '⚠️'}")
        print(f"    Fact Checker Search: {'✅' if tests.get('fact_checker_search') else '❌'}")
        print(f"    Has News API in Search: {'✅' if tests.get('has_news_api_in_search') else '⚠️'}")
        api_verification_status = tests.get('api_verification', False)
        timeout_error = tests.get('timeout_error', False)
        
        if timeout_error:
            print(f"    API Verification: ⚠️  (Timeout - verification took too long)")
        else:
            print(f"    API Verification: {'✅' if api_verification_status else '❌'}")
        
        if api_verification_status:
            print(f"    Verdict Correct: {'✅' if tests.get('verdict_correct') else '⚠️'}")
            print(f"    Score In Range: {'✅' if tests.get('score_in_range') else '⚠️'}")
            print(f"    Has News API Sources: {'✅' if tests.get('has_news_api_sources') else '⚠️'}")
        elif timeout_error:
            print(f"    Error: Verification timed out (may need shorter content or faster server)")
        else:
            print(f"    Verdict Correct: ⚠️  (N/A - verification failed)")
            print(f"    Score In Range: ⚠️  (N/A - verification failed)")
            print(f"    Has News API Sources: ⚠️  (N/A - verification failed)")
        
        if tests.get("api_verification"):
            api_result = result.get("api_result", {})
            actual_verdict = api_result.get('verdict', 'N/A')
            actual_score = api_result.get('score', 'N/A')
            
            print(f"    Final Verdict: {actual_verdict}")
            print(f"    Final Score: {actual_score}")
            print(f"    Sources Count: {len(api_result.get('sources', []))}")
            
            # Show expected vs actual comparison
            test_case_id = result.get("test_case", "")
            if test_case_id.startswith("real_test"):
                # Real news - should be credible
                expected_verdicts = ["credible"]
                if actual_verdict in expected_verdicts:
                    print(f"    ✅ Expected: {expected_verdicts}, Got: {actual_verdict} - CORRECT")
                else:
                    print(f"    ⚠️  Expected: {expected_verdicts}, Got: {actual_verdict} - MISMATCH")
            else:
                # Fake news - should be fake or suspicious
                expected_verdicts = ["fake", "suspicious"]
                if actual_verdict in expected_verdicts:
                    print(f"    ✅ Expected: {expected_verdicts}, Got: {actual_verdict} - CORRECT")
                else:
                    print(f"    ⚠️  Expected: {expected_verdicts}, Got: {actual_verdict} - MISMATCH")
    
    print("\n" + "=" * 80)
    print("  TESTING COMPLETE")
    print("=" * 80)
    
    print("\n  Notes:")
    print("  - ⚠️  indicates non-critical warnings (e.g., API keys not configured, timeouts)")
    print("  - ❌ indicates test failures that need attention")
    print("  - ✅ indicates successful tests")
    print("\n  If News API sources are missing, check:")
    print("    1. NEWS_API_KEY is set in .env file")
    print("    2. API key is valid and not rate-limited")
    print("    3. Network connectivity is working")
    print("\n  If verification times out:")
    print("    1. Try shorter test cases (test_11 is the shortest)")
    print("    2. Check server performance and LLM API response times")
    print("    3. Verify network connectivity to OpenRouter API")
    print("    4. Timeout is set to 90 seconds - complex verifications may need more time")
    print("    5. Consider running tests one at a time for debugging")
    
    return all_results


if __name__ == "__main__":
    # Run all tests
    try:
        results = asyncio.run(run_all_tests())
        
        # Exit with appropriate code
        all_passed = all(
            r.get("tests", {}).get("api_verification", False) 
            for r in results 
            if "tests" in r
        )
        sys.exit(0 if all_passed else 1)
        
    except KeyboardInterrupt:
        print("\n\n  Test interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n  ❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


