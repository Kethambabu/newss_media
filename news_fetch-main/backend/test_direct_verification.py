"""
Direct test of fact checker agent (without API server)
This shows actual results from the verification system
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app.agents.fact_checker import fact_checker_agent
from app.utils.logger import setup_logger

logger = setup_logger("direct_test")

def test_verification(content: str, test_name: str, expected_verdict: list):
    """Test verification directly using fact checker agent"""
    print(f"\n{'='*80}")
    print(f"Testing: {test_name}")
    print(f"{'='*80}")
    print(f"Content: {content[:100]}...")
    print(f"Expected Verdict: {expected_verdict}")
    
    try:
        # Initialize agent if needed
        if not fact_checker_agent._initialized:
            print("Initializing fact checker agent...")
            fact_checker_agent.initialize()
        
        # Run verification
        print("Running verification...")
        result = fact_checker_agent.verify("text", content)
        
        actual_verdict = result.get('verdict', 'N/A')
        actual_score = result.get('score', 'N/A')
        
        print(f"\n[RESULT] Verification completed!")
        print(f"   Actual Verdict: {actual_verdict}")
        print(f"   Actual Score: {actual_score}")
        print(f"   Confidence: {result.get('confidence', 'N/A')}")
        print(f"   Sources: {len(result.get('sources', []))}")
        print(f"   Factors: {len(result.get('factors', []))}")
        
        # Check if verdict matches expected
        if actual_verdict in expected_verdict:
            print(f"   [CORRECT] Expected {expected_verdict}, Got {actual_verdict}")
            verdict_match = True
        else:
            print(f"   [MISMATCH] Expected {expected_verdict}, Got {actual_verdict}")
            verdict_match = False
        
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
            for factor in factors:
                print(f"     - {factor.get('name', 'N/A')}: {factor.get('status', 'N/A')}")
                print(f"       Detail: {factor.get('detail', 'N/A')[:80]}...")
        
        print(f"\n   Summary: {result.get('summary', 'N/A')[:200]}...")
        
        return {
            "success": True,
            "verdict": actual_verdict,
            "score": actual_score,
            "expected": expected_verdict,
            "match": verdict_match
        }
    except Exception as e:
        print(f"[ERROR] Error: {e}")
        import traceback
        traceback.print_exc()
        return {"success": False, "error": str(e)}


def main():
    """Run direct tests"""
    print("="*80)
    print("DIRECT FACT CHECKER VERIFICATION TEST")
    print("Testing without API server - direct agent calls")
    print("="*80)
    
    results = []
    
    # Test 1: Short fake news (fastest)
    print("\n\n[TEST 1] Short Fake News")
    test1 = test_verification(
        content="Fake news claim: The moon is made of cheese.",
        test_name="Short Fake News Test",
        expected_verdict=["fake", "suspicious"]
    )
    results.append(("Test 1 (Fake - Short)", test1))
    
    # Test 2: Real news
    print("\n\n[TEST 2] Real Technology News")
    test2 = test_verification(
        content="OpenAI has announced the release of GPT-4, an advanced language model with improved reasoning capabilities and multimodal features.",
        test_name="Real Technology News",
        expected_verdict=["credible"]
    )
    results.append(("Test 2 (Real - Tech)", test2))
    
    # Test 3: Another fake news
    print("\n\n[TEST 3] Fake Celebrity Claim")
    test3 = test_verification(
        content="Elon Musk has declared that Tesla will give away free cars to every person in the world.",
        test_name="Fake Tesla Giveaway",
        expected_verdict=["fake", "suspicious"]
    )
    results.append(("Test 3 (Fake - Tesla)", test3))
    
    # Summary
    print(f"\n\n{'='*80}")
    print("TEST SUMMARY")
    print(f"{'='*80}")
    
    for test_name, result in results:
        if result.get('success'):
            status = "[PASS]" if result.get('match') else "[FAIL]"
            verdict = result.get('verdict', 'N/A')
            score = result.get('score', 'N/A')
            print(f"{test_name}: {status}")
            print(f"  Verdict: {verdict}, Score: {score}")
        else:
            print(f"{test_name}: [ERROR] {result.get('error', 'Unknown error')}")
    
    print(f"\n{'='*80}")
    print("EXPECTED VS ACTUAL RESULTS")
    print(f"{'='*80}")
    print("\nFor Fake News Tests:")
    print("  Expected: verdict in ['fake', 'suspicious'], score 0-40")
    print("  Actual results shown above")
    print("\nFor Real News Tests:")
    print("  Expected: verdict = 'credible', score 60-100")
    print("  Actual results shown above")

if __name__ == "__main__":
    main()

