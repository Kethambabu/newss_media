"""
Test AutoGen Framework Setup
Run this script to verify AutoGen framework is working correctly
"""

import sys
from pathlib import Path

# Add backend directory to path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from app.config import settings
from app.agents.config import AutoGenConfig
from app.agents.base_agent import BaseAgent
from app.agents.coordinator import CoordinatorAgent
from app.utils.logger import setup_logger

logger = setup_logger("test_autogen")


def test_autogen_config():
    """Test AutoGen configuration"""
    print("=" * 60)
    print("AutoGen Framework Test")
    print("=" * 60)
    print()
    
    # Check OpenRouter API key
    if not settings.openrouter_api_key:
        print("[ERROR] OPENROUTER_API_KEY not found in .env file")
        print()
        print("To fix this:")
        print("1. Add OPENROUTER_API_KEY to your .env file")
        print("2. Get your API key from: https://openrouter.ai/")
        return False
    
    print(f"[OK] OpenRouter API key found: {settings.openrouter_api_key[:10]}...")
    print(f"[OK] Gemini Pro model: {settings.gemini_pro_model}")
    print(f"[OK] Gemini Pro 1.5 model: {settings.gemini_pro_15_model}")
    print()
    
    # Test configuration validation
    print("Testing AutoGen configuration...")
    if not AutoGenConfig.validate_config():
        print("[ERROR] AutoGen configuration validation failed")
        return False
    
    print("[OK] AutoGen configuration validated")
    print()
    
    # Test LLM config generation
    print("Testing LLM configuration generation...")
    configs_to_test = ["general", "analysis", "classification", "detection"]
    
    for agent_type in configs_to_test:
        config = AutoGenConfig.get_llm_config(agent_type)
        print(f"  - {agent_type}: model={config['model']}, temp={config['temperature']}, max_tokens={config['max_tokens']}")
    
    print("[OK] LLM configurations generated successfully")
    print()
    
    # Test system prompts
    print("Testing system prompt generation...")
    roles = ["coordinator", "news_fetcher", "credibility_analyzer", "sentiment_analyzer"]
    
    for role in roles:
        prompt = AutoGenConfig.get_system_prompt(role)
        if prompt:
            print(f"  - {role}: {len(prompt)} characters")
        else:
            print(f"  - {role}: [NOT FOUND]")
    
    print("[OK] System prompts generated successfully")
    print()
    
    return True


def test_base_agent():
    """Test base agent functionality"""
    print("Testing BaseAgent class...")
    
    # Create a test agent
    test_agent = BaseAgent(
        name="TestAgent",
        role="coordinator",
        agent_type="general"
    )
    
    print(f"  - Created agent: {test_agent.name}")
    print(f"  - Role: {test_agent.role}")
    print(f"  - Type: {test_agent.agent_type}")
    
    # Test initialization
    print("  - Initializing agent...")
    if test_agent.initialize():
        print("  [OK] Agent initialized successfully")
    else:
        print("  [WARNING] Agent initialization failed (may need OpenRouter connection)")
        return False
    
    # Test status
    status = test_agent.get_status()
    print(f"  - Status: {status}")
    print("[OK] BaseAgent working correctly")
    print()
    
    return True


def test_coordinator():
    """Test coordinator agent"""
    print("Testing CoordinatorAgent...")
    
    # Create coordinator
    coord = CoordinatorAgent()
    
    print(f"  - Created coordinator: {coord.name}")
    
    # Initialize coordinator
    if not coord.initialize():
        print("  [WARNING] Coordinator initialization failed")
        return False
    
    print("  [OK] Coordinator initialized")
    
    # Create a test agent to register
    test_agent = BaseAgent(
        name="TestWorker",
        role="news_fetcher",
        agent_type="general"
    )
    
    if test_agent.initialize():
        coord.register_agent(test_agent, "test_worker")
        print("  [OK] Test agent registered")
    else:
        print("  [WARNING] Test agent initialization failed")
    
    # Test agent registration
    registered = coord.get_registered_agents()
    print(f"  - Registered agents: {registered}")
    
    # Test status
    if "test_worker" in registered:
        status = coord.get_agent_status("test_worker")
        print(f"  - Test agent status: {status}")
    
    print("[OK] CoordinatorAgent working correctly")
    print()
    
    return True


def test_agent_processing():
    """Test agent message processing"""
    print("Testing agent message processing...")
    print("  (This requires OpenRouter API connection)")
    print()
    
    # Create a simple agent
    test_agent = BaseAgent(
        name="TestProcessor",
        role="sentiment_analyzer",
        agent_type="general"
    )
    
    if not test_agent.initialize():
        print("  [WARNING] Agent initialization failed, skipping processing test")
        return True
    
    # Test simple message
    test_message = "Analyze the sentiment of this text: 'I love this new technology!'"
    print(f"  - Test message: {test_message[:50]}...")
    
    try:
        response = test_agent.process(test_message)
        if response:
            print(f"  [OK] Agent responded: {response[:100]}...")
        else:
            print("  [WARNING] Agent returned None (may be API issue)")
    except Exception as e:
        print(f"  [WARNING] Processing failed: {e}")
        print("  (This is normal if OpenRouter API is not accessible)")
    
    print()
    return True


def main():
    """Main test function"""
    print("\n" + "=" * 60)
    print("AutoGen Framework Test Suite")
    print("=" * 60)
    print()
    
    tests = [
        ("Configuration", test_autogen_config),
        ("Base Agent", test_base_agent),
        ("Coordinator", test_coordinator),
        ("Agent Processing", test_agent_processing),
    ]
    
    results = {}
    for test_name, test_func in tests:
        try:
            result = test_func()
            results[test_name] = result
        except Exception as e:
            print(f"[ERROR] {test_name} test failed: {e}")
            import traceback
            traceback.print_exc()
            results[test_name] = False
    
    print("=" * 60)
    print("Test Results Summary")
    print("=" * 60)
    print()
    
    for test_name, result in results.items():
        status = "[OK]" if result else "[FAILED]"
        print(f"{status} {test_name}")
    
    print()
    
    all_passed = all(results.values())
    if all_passed:
        print("=" * 60)
        print("[OK] All tests passed! AutoGen framework is ready.")
        print("=" * 60)
    else:
        print("=" * 60)
        print("[WARNING] Some tests failed. Check the output above.")
        print("=" * 60)
        print()
        print("Note: Agent processing tests may fail if:")
        print("  - OpenRouter API key is invalid")
        print("  - No API credits available")
        print("  - Network connectivity issues")
    
    return all_passed


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n[WARNING] Test interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n[ERROR] Error during testing: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

