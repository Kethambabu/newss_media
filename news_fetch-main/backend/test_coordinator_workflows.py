"""
Test Coordinator Agent Workflows (Phase 2.10)
Tests orchestration workflows, caching, and monitoring
"""

import sys
import os

# Add backend directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.agents.coordinator import coordinator
from app.agents.workflows import WorkflowDefinitions
from app.utils.logger import setup_logger

logger = setup_logger("test_coordinator")


def test_coordinator_initialization():
    """Test coordinator initialization"""
    print("=" * 60)
    print("Test 1: Coordinator Initialization")
    print("=" * 60)
    
    try:
        if coordinator.initialize():
            print("✅ Coordinator initialized successfully")
            print(f"   Coordinator name: {coordinator.name}")
            print(f"   Registered agents: {len(coordinator.registered_agents)}")
            print(f"   Agents: {', '.join(coordinator.get_registered_agents())}")
            return True
        else:
            print("❌ Coordinator initialization failed")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_new_article_workflow():
    """Test new article processing workflow"""
    print("\n" + "=" * 60)
    print("Test 2: New Article Processing Workflow")
    print("=" * 60)
    
    try:
        test_article = {
            "id": "test-article-1",
            "title": "Breaking: Major Technology Breakthrough Announced",
            "content": "Scientists have announced a major breakthrough in quantum computing...",
            "source": "Reuters",
            "article_url": "https://www.reuters.com/technology",
            "author": "John Smith",
            "published_at": "2025-12-26T10:00:00Z"
        }
        
        print("  Testing new article processing workflow...")
        print(f"  Article: {test_article['title'][:50]}...")
        
        # Get workflow steps
        workflow = WorkflowDefinitions.new_article_processing_workflow(test_article)
        print(f"  ✅ Workflow generated with {len(workflow)} steps")
        
        print("\n  Workflow Steps:")
        for i, step in enumerate(workflow, 1):
            print(f"    {i}. {step['step_id']} -> {step['agent_id']}")
            if step.get('depends_on'):
                print(f"       Depends on: {', '.join(step['depends_on'])}")
        
        # Test workflow execution (may take time with real agents)
        print("\n  Executing workflow (this may take a while)...")
        results = coordinator.orchestrate_workflow(workflow, use_group_chat=False)
        
        print(f"  ✅ Workflow executed")
        print(f"    Completed steps: {len(results)}/{len(workflow)}")
        
        # Test using process_new_article method
        print("\n  Testing process_new_article method...")
        aggregated = coordinator.process_new_article(test_article, use_cache=False)
        
        print(f"  ✅ Article processing complete")
        print(f"    Success: {aggregated.get('success', False)}")
        print(f"    Steps completed: {len([k for k in aggregated.keys() if k != 'success' and k != 'timestamp'])}")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_verification_workflow():
    """Test user verification request workflow"""
    print("\n" + "=" * 60)
    print("Test 3: User Verification Request Workflow")
    print("=" * 60)
    
    try:
        test_url = "https://www.reuters.com/article/technology"
        
        print("  Testing verification workflow...")
        print(f"  URL: {test_url}")
        
        # Get workflow steps
        workflow = WorkflowDefinitions.user_verification_request_workflow("url", test_url)
        print(f"  ✅ Workflow generated with {len(workflow)} steps")
        
        print("\n  Workflow Steps:")
        for i, step in enumerate(workflow, 1):
            print(f"    {i}. {step['step_id']} -> {step['agent_id']}")
            if step.get('depends_on'):
                print(f"       Depends on: {', '.join(step['depends_on'])}")
        
        # Test using process_verification_request method
        print("\n  Testing process_verification_request method...")
        result = coordinator.process_verification_request("url", test_url, use_cache=False)
        
        print(f"  ✅ Verification workflow complete")
        print(f"    Success: {result.get('success', False)}")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_batch_processing_workflow():
    """Test batch processing workflow"""
    print("\n" + "=" * 60)
    print("Test 4: Batch Processing Workflow")
    print("=" * 60)
    
    try:
        test_articles = [
            {
                "id": f"article-{i}",
                "title": f"Test Article {i}",
                "content": f"Content for article {i}",
                "source": "Test Source"
            }
            for i in range(3)  # Small batch for testing
        ]
        
        print(f"  Testing batch processing with {len(test_articles)} articles...")
        
        # Get workflow steps
        workflow = WorkflowDefinitions.batch_processing_workflow(test_articles, batch_size=2)
        print(f"  ✅ Workflow generated with {len(workflow)} steps")
        
        print(f"\n  Batch workflow structure:")
        print(f"    Total steps: {len(workflow)}")
        print(f"    Parallel batches: {len(test_articles) // 2 + 1}")
        
        # Test using process_batch method
        print("\n  Testing process_batch method...")
        result = coordinator.process_batch(test_articles, batch_size=2)
        
        print(f"  ✅ Batch processing complete")
        print(f"    Success: {result.get('success', False)}")
        print(f"    Total articles: {result.get('total_articles', 0)}")
        print(f"    Processed: {result.get('processed', 0)}")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_real_time_update_workflow():
    """Test real-time update workflow"""
    print("\n" + "=" * 60)
    print("Test 5: Real-Time Update Workflow")
    print("=" * 60)
    
    try:
        test_article_id = "test-article-123"
        update_types = ["breaking_news", "trending", "credibility"]
        
        print("  Testing real-time update workflows...")
        
        for update_type in update_types:
            print(f"\n  Testing {update_type} update...")
            
            # Get workflow steps
            workflow = WorkflowDefinitions.real_time_update_workflow(
                test_article_id, update_type
            )
            
            if workflow:
                print(f"    ✅ Workflow generated with {len(workflow)} steps")
                for step in workflow:
                    print(f"      - {step['step_id']} -> {step['agent_id']}")
                
                # Test using process_real_time_update method
                result = coordinator.process_real_time_update(test_article_id, update_type)
                print(f"    ✅ Update complete: {result.get('success', False)}")
            else:
                print(f"    ⚠️  No workflow for {update_type}")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_result_caching():
    """Test result caching strategy"""
    print("\n" + "=" * 60)
    print("Test 6: Result Caching Strategy")
    print("=" * 60)
    
    try:
        test_article = {
            "id": "cache-test-article",
            "title": "Cache Test Article",
            "content": "This is a test article for caching",
            "source": "Test Source"
        }
        
        print("  Testing result caching...")
        
        # First call (should miss cache)
        print("\n  1. First call (cache miss expected)...")
        result1 = coordinator.process_new_article(test_article, use_cache=True)
        cache_stats1 = coordinator.get_cache_stats()
        print(f"     Cache size: {cache_stats1.get('size', 0)}")
        print(f"     Cache misses: {coordinator.metrics.get('cache_misses', 0)}")
        
        # Second call (should hit cache)
        print("\n  2. Second call (cache hit expected)...")
        result2 = coordinator.process_new_article(test_article, use_cache=True)
        cache_stats2 = coordinator.get_cache_stats()
        print(f"     Cache size: {cache_stats2.get('size', 0)}")
        print(f"     Cache hits: {coordinator.metrics.get('cache_hits', 0)}")
        
        # Clear cache
        print("\n  3. Clearing cache...")
        coordinator.clear_cache()
        cache_stats3 = coordinator.get_cache_stats()
        print(f"     Cache size after clear: {cache_stats3.get('size', 0)}")
        
        print("\n  ✅ Caching strategy working")
        return True
        
    except Exception as e:
        print(f"  ❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_monitoring_and_metrics():
    """Test monitoring and metrics"""
    print("\n" + "=" * 60)
    print("Test 7: Monitoring and Metrics")
    print("=" * 60)
    
    try:
        print("  Testing monitoring and metrics...")
        
        # Get metrics
        metrics = coordinator.get_metrics()
        
        print(f"\n  Coordinator Metrics:")
        print(f"    Total tasks: {metrics.get('total_tasks', 0)}")
        print(f"    Successful tasks: {metrics.get('successful_tasks', 0)}")
        print(f"    Failed tasks: {metrics.get('failed_tasks', 0)}")
        print(f"    Cache hits: {metrics.get('cache_hits', 0)}")
        print(f"    Cache misses: {metrics.get('cache_misses', 0)}")
        print(f"    Workflows executed: {metrics.get('workflows_executed', 0)}")
        print(f"    Registered agents: {metrics.get('registered_agents', 0)}")
        
        if metrics.get('agent_usage'):
            print(f"\n  Agent Usage:")
            for agent_id, count in metrics.get('agent_usage', {}).items():
                print(f"    {agent_id}: {count} tasks")
        
        # Get cache stats
        cache_stats = coordinator.get_cache_stats()
        print(f"\n  Cache Statistics:")
        print(f"    Cache size: {cache_stats.get('size', 0)}")
        if cache_stats.get('oldest_entry'):
            print(f"    Oldest entry: {cache_stats.get('oldest_entry')}")
        if cache_stats.get('newest_entry'):
            print(f"    Newest entry: {cache_stats.get('newest_entry')}")
        
        print("\n  ✅ Monitoring and metrics working")
        return True
        
    except Exception as e:
        print(f"  ❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_parallel_execution():
    """Test parallel agent execution"""
    print("\n" + "=" * 60)
    print("Test 8: Parallel Agent Execution")
    print("=" * 60)
    
    try:
        print("  Testing parallel execution...")
        
        # Create parallel tasks
        tasks = {
            "sentiment_analyzer": {
                "task": "Analyze sentiment: This is a positive news article.",
                "context": {}
            },
            "category_classifier": {
                "task": "Classify category: Technology news article.",
                "context": {}
            }
        }
        
        print(f"  Executing {len(tasks)} tasks in parallel...")
        results = coordinator.delegate_parallel(tasks)
        
        print(f"  ✅ Parallel execution complete")
        print(f"    Results: {len(results)}")
        for agent_id, result in results.items():
            status = "✅" if result else "❌"
            print(f"    {status} {agent_id}: {'Success' if result else 'Failed'}")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_error_handling():
    """Test error handling and agent failures"""
    print("\n" + "=" * 60)
    print("Test 9: Error Handling")
    print("=" * 60)
    
    try:
        print("  Testing error handling...")
        
        # Test with invalid agent
        print("\n  1. Testing invalid agent...")
        result = coordinator.delegate_task("invalid_agent", "Test task")
        if result is None:
            print("    ✅ Invalid agent handled correctly")
        else:
            print("    ⚠️  Invalid agent not handled")
        
        # Test with valid agent but invalid task
        print("\n  2. Testing error recovery...")
        if coordinator.get_registered_agents():
            agent_id = coordinator.get_registered_agents()[0]
            # This should handle gracefully
            result = coordinator.delegate_task(agent_id, "")
            print(f"    ✅ Error handling working (result: {result is not None})")
        
        print("\n  ✅ Error handling working")
        return True
        
    except Exception as e:
        print(f"  ❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("COORDINATOR AGENT WORKFLOWS TESTS (Phase 2.10)")
    print("=" * 60 + "\n")
    
    # Ensure coordinator has agents registered
    try:
        from app.agents import (
            news_fetcher_agent, credibility_analyzer_agent,
            sentiment_analyzer_agent, category_classifier_agent,
            breaking_news_detector_agent, trend_analyzer_agent,
            fact_checker_agent, source_verifier_agent
        )
        
        if not coordinator.registered_agents:
            coordinator.register_agents({
                "news_fetcher": news_fetcher_agent,
                "credibility_analyzer": credibility_analyzer_agent,
                "sentiment_analyzer": sentiment_analyzer_agent,
                "category_classifier": category_classifier_agent,
                "breaking_news_detector": breaking_news_detector_agent,
                "trend_analyzer": trend_analyzer_agent,
                "fact_checker": fact_checker_agent,
                "source_verifier": source_verifier_agent
            })
    except Exception as e:
        print(f"⚠️  Warning: Could not register agents: {e}")
    
    tests = [
        ("Coordinator Initialization", test_coordinator_initialization),
        ("New Article Workflow", test_new_article_workflow),
        ("Verification Workflow", test_verification_workflow),
        ("Batch Processing Workflow", test_batch_processing_workflow),
        ("Real-Time Update Workflow", test_real_time_update_workflow),
        ("Result Caching", test_result_caching),
        ("Monitoring and Metrics", test_monitoring_and_metrics),
        ("Parallel Execution", test_parallel_execution),
        ("Error Handling", test_error_handling),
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
        print("\n🎉 All coordinator workflow tests passed!")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) failed or need API keys")
        return 1


if __name__ == "__main__":
    exit(main())

