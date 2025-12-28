"""
Quick test script to test a single verification and see actual results
"""
import asyncio
import httpx
import json

BASE_URL = "http://localhost:8000"

async def test_verification(content: str, test_name: str, expected_verdict: list):
    """Test a single verification"""
    print(f"\n{'='*80}")
    print(f"Testing: {test_name}")
    print(f"{'='*80}")
    print(f"Content: {content[:100]}...")
    print(f"Expected Verdict: {expected_verdict}")
    
    try:
        async with httpx.AsyncClient(base_url=BASE_URL, timeout=120.0) as client:
            response = await client.post(
                "/api/v1/news/verify",
                json={
                    "type": "text",
                    "content": content
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                actual_verdict = result.get('verdict', 'N/A')
                actual_score = result.get('score', 'N/A')
                
                print(f"\n[SUCCESS] Verification completed!")
                print(f"   Actual Verdict: {actual_verdict}")
                print(f"   Actual Score: {actual_score}")
                print(f"   Confidence: {result.get('confidence', 'N/A')}")
                print(f"   Sources: {len(result.get('sources', []))}")
                print(f"   Factors: {len(result.get('factors', []))}")
                
                # Check if verdict matches expected
                if actual_verdict in expected_verdict:
                    print(f"   [CORRECT] Expected {expected_verdict}, Got {actual_verdict}")
                else:
                    print(f"   [MISMATCH] Expected {expected_verdict}, Got {actual_verdict}")
                
                # Show sources
                sources = result.get('sources', [])
                if sources:
                    print(f"\n   Sources found:")
                    for i, source in enumerate(sources[:3], 1):
                        print(f"     {i}. {source.get('name', 'N/A')}")
                        print(f"        URL: {source.get('url', 'N/A')[:60]}...")
                        print(f"        Match: {source.get('match', 'N/A')}")
                
                # Show factors
                factors = result.get('factors', [])
                if factors:
                    print(f"\n   Verification Factors:")
                    for factor in factors[:3]:
                        print(f"     - {factor.get('name', 'N/A')}: {factor.get('status', 'N/A')}")
                
                print(f"\n   Summary: {result.get('summary', 'N/A')[:200]}...")
                
                return {
                    "success": True,
                    "verdict": actual_verdict,
                    "score": actual_score,
                    "expected": expected_verdict,
                    "match": actual_verdict in expected_verdict
                }
            else:
                print(f"[ERROR] API returned status {response.status_code}")
                print(f"   Response: {response.text[:500]}")
                return {"success": False, "status_code": response.status_code}
                
    except httpx.ConnectError:
        print("WARNING: Server not running. Start server first:")
        print("   python -m uvicorn app.main:app --reload")
        return {"success": False, "error": "server_not_running"}
    except Exception as e:
        print(f"[ERROR] Error: {e}")
        return {"success": False, "error": str(e)}


async def main():
    """Run quick tests"""
    print("="*80)
    print("QUICK VERIFICATION TEST")
    print("="*80)
    
    # Test 1: Short fake news (should be fast)
    test1 = await test_verification(
        content="Fake news claim: The moon is made of cheese.",
        test_name="Short Fake News Test",
        expected_verdict=["fake", "suspicious"]
    )
    
    # Test 2: Real news
    test2 = await test_verification(
        content="OpenAI has announced the release of GPT-4, an advanced language model with improved reasoning capabilities.",
        test_name="Real Technology News",
        expected_verdict=["credible"]
    )
    
    # Summary
    print(f"\n{'='*80}")
    print("TEST SUMMARY")
    print(f"{'='*80}")
    print(f"Test 1 (Fake): {'[PASS]' if test1.get('match') else '[FAIL]'}")
    print(f"Test 2 (Real): {'[PASS]' if test2.get('match') else '[FAIL]'}")
    
    if test1.get('success') and test2.get('success'):
        print(f"\n[SUCCESS] Both tests completed successfully!")
        print(f"   Fake news verdict: {test1.get('verdict')} (score: {test1.get('score')})")
        print(f"   Real news verdict: {test2.get('verdict')} (score: {test2.get('score')})")

if __name__ == "__main__":
    asyncio.run(main())

