# Phase 2.1: AutoGen Framework - Manual Testing Guide

## Overview

This guide explains how to manually test the AutoGen framework implementation.

## Prerequisites

1. ✅ OpenRouter API key configured in `.env`
2. ✅ All Phase 1 components working (Pinecone, OpenRouter, MySQL)
3. ✅ AutoGen installed: `pip install pyautogen==0.10.0`

## Quick Test

Run the automated test script:

```powershell
cd backend
python test_autogen_framework.py
```

Expected output:
```
[OK] Configuration
[OK] Base Agent
[OK] Coordinator
[OK] Agent Processing
[OK] All tests passed! AutoGen framework is ready.
```

## Manual Testing Steps

### Test 1: Configuration Validation

```python
from app.agents.config import AutoGenConfig

# Test configuration validation
is_valid = AutoGenConfig.validate_config()
print(f"Config valid: {is_valid}")

# Test LLM config generation
config = AutoGenConfig.get_llm_config("general")
print(f"Model: {config['model']}")
print(f"Temperature: {config['temperature']}")
print(f"Max tokens: {config['max_tokens']}")

# Test system prompts
prompt = AutoGenConfig.get_system_prompt("coordinator")
print(f"System prompt length: {len(prompt)}")
```

**Expected Result:**
- Config validation returns `True`
- LLM config contains model, temperature, max_tokens
- System prompt is a non-empty string

### Test 2: Base Agent Creation

```python
from app.agents.base_agent import BaseAgent

# Create a test agent
agent = BaseAgent(
    name="TestAgent",
    role="sentiment_analyzer",
    agent_type="general"
)

# Check agent properties
print(f"Agent name: {agent.name}")
print(f"Agent role: {agent.role}")
print(f"Agent type: {agent.agent_type}")

# Initialize agent
success = agent.initialize()
print(f"Initialization: {success}")

# Get status
status = agent.get_status()
print(f"Status: {status}")
```

**Expected Result:**
- Agent created successfully
- Initialization returns `True`
- Status shows `initialized: True`

### Test 3: Agent Message Processing

```python
from app.agents.base_agent import BaseAgent

# Create and initialize agent
agent = BaseAgent(
    name="SentimentAgent",
    role="sentiment_analyzer",
    agent_type="classification"
)
agent.initialize()

# Process a message
message = "Analyze the sentiment: 'I love this new technology!'"
response = agent.process(message)

print(f"Response: {response}")
```

**Expected Result:**
- Agent processes message
- Returns a response string (may take 5-10 seconds)
- Response contains sentiment analysis

### Test 4: Coordinator Agent

```python
from app.agents.coordinator import CoordinatorAgent
from app.agents.base_agent import BaseAgent

# Create coordinator
coordinator = CoordinatorAgent()
coordinator.initialize()

# Create worker agents
worker1 = BaseAgent("Worker1", "sentiment_analyzer", "classification")
worker2 = BaseAgent("Worker2", "category_classifier", "classification")

worker1.initialize()
worker2.initialize()

# Register agents
coordinator.register_agent(worker1, "sentiment_worker")
coordinator.register_agent(worker2, "category_worker")

# Check registered agents
print(f"Registered: {coordinator.get_registered_agents()}")

# Delegate a task
result = coordinator.delegate_task(
    "sentiment_worker",
    "Analyze sentiment: 'This is great news!'"
)
print(f"Result: {result}")
```

**Expected Result:**
- Coordinator initializes successfully
- Agents register correctly
- Task delegation returns a response

### Test 5: Parallel Task Execution

```python
from app.agents.coordinator import CoordinatorAgent
from app.agents.base_agent import BaseAgent

# Setup
coordinator = CoordinatorAgent()
coordinator.initialize()

agent1 = BaseAgent("Agent1", "sentiment_analyzer", "classification")
agent2 = BaseAgent("Agent2", "category_classifier", "classification")

agent1.initialize()
agent2.initialize()

coordinator.register_agent(agent1, "sentiment")
coordinator.register_agent(agent2, "category")

# Execute parallel tasks
tasks = {
    "sentiment": {
        "task": "Analyze sentiment: 'Amazing breakthrough in AI!'",
        "context": None
    },
    "category": {
        "task": "Classify: 'New AI model released'",
        "context": None
    }
}

results = coordinator.delegate_parallel(tasks)
print(f"Results: {results}")
```

**Expected Result:**
- Both tasks execute in parallel
- Results dictionary contains responses from both agents
- Execution is faster than sequential

### Test 6: Workflow Orchestration

```python
from app.agents.coordinator import CoordinatorAgent
from app.agents.base_agent import BaseAgent

# Setup
coordinator = CoordinatorAgent()
coordinator.initialize()

# Create agents
sentiment_agent = BaseAgent("Sentiment", "sentiment_analyzer", "classification")
category_agent = BaseAgent("Category", "category_classifier", "classification")

sentiment_agent.initialize()
category_agent.initialize()

coordinator.register_agent(sentiment_agent, "sentiment")
coordinator.register_agent(category_agent, "category")

# Define workflow
workflow = [
    {
        "step_id": "step1",
        "agent_id": "sentiment",
        "task": "Analyze sentiment: 'Great news about technology!'",
        "depends_on": []
    },
    {
        "step_id": "step2",
        "agent_id": "category",
        "task": "Classify the article based on sentiment analysis",
        "depends_on": ["step1"],
        "context": {}
    }
]

# Execute workflow
results = coordinator.orchestrate_workflow(workflow)
print(f"Workflow results: {results}")
```

**Expected Result:**
- Workflow executes steps in order
- Step 2 receives result from step 1
- Both steps complete successfully

## Testing Error Handling

### Test Retry Logic

```python
from app.agents.base_agent import BaseAgent

# Create agent with retry
agent = BaseAgent(
    name="TestAgent",
    role="sentiment_analyzer",
    agent_type="general",
    max_retries=3
)
agent.initialize()

# Process message (will retry on failure)
try:
    response = agent.process("Test message")
    print(f"Success: {response}")
except Exception as e:
    print(f"Failed after retries: {e}")
```

## Common Issues and Solutions

### Issue: "Agent initialization failed"
**Solution:**
- Check OpenRouter API key in `.env`
- Verify API key is valid
- Check network connectivity

### Issue: "404 Not Found" error
**Solution:**
- Verify `OPENROUTER_BASE_URL` is correct: `https://openrouter.ai/api/v1`
- Check model name is correct

### Issue: "Rate limit exceeded"
**Solution:**
- Wait a few minutes
- Check OpenRouter dashboard for usage limits
- Reduce number of concurrent requests

### Issue: "No response from agent"
**Solution:**
- Check OpenRouter API credits
- Verify model is available
- Check logs for detailed error messages

## Verification Checklist

- [ ] Configuration validation passes
- [ ] Base agent can be created and initialized
- [ ] Agent can process messages and return responses
- [ ] Coordinator can register multiple agents
- [ ] Coordinator can delegate tasks
- [ ] Parallel task execution works
- [ ] Workflow orchestration works
- [ ] Error handling and retries work
- [ ] All agents use correct system prompts
- [ ] Temperature and max_tokens are set correctly per agent type

## Next Steps

After Phase 2.1 is verified:
1. Proceed to Phase 2.2: News Fetcher Agent
2. Implement specialized agents using the base class
3. Integrate agents with database and Pinecone

## Support

If you encounter issues:
1. Check logs: `backend/logs/app.log`
2. Run test script: `python test_autogen_framework.py`
3. Verify OpenRouter API key and credits
4. Check AutoGen version: `pip show pyautogen`

