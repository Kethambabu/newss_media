# AutoGen Agent-to-Agent Communication

## Overview

All agents now communicate using **AutoGen framework** for true agent-to-agent communication. This document explains how agents interact with each other using AutoGen's native communication features.

## Implementation Details

### 1. Agent Communication Methods

#### Direct Agent-to-Agent Communication
```python
# Agent A can directly communicate with Agent B using AutoGen
response = agent_a.communicate_with_agent(
    target_agent=agent_b,
    message="Please analyze this article"
)
```

**How it works:**
- Uses `agent.initiate_chat()` with another agent's AutoGen agent object
- Agents communicate directly via AutoGen's chat protocol
- Responses are extracted from AutoGen's chat history

#### Coordinator-Based Communication
```python
# Coordinator delegates tasks using AutoGen
response = coordinator.delegate_task(
    agent_id="sentiment_analyzer",
    task="Analyze sentiment: 'Great news!'"
)
```

**How it works:**
- Coordinator calls `agent.process()` which uses AutoGen
- Each agent's `process()` method uses AutoGen's `UserProxyAgent` and `initiate_chat()`
- All communication flows through AutoGen framework

### 2. AutoGen Communication Flow

```
User/Coordinator
    ↓
agent.process(message)
    ↓
UserProxyAgent.initiate_chat()
    ↓
AssistantAgent (AutoGen agent)
    ↓
LLM (via OpenRouter)
    ↓
Response extracted from chat history
```

### 3. Multi-Agent Group Chat

For complex workflows requiring multiple agents to collaborate:

```python
# Create group chat with multiple agents
result = coordinator.create_group_chat(
    agent_ids=["sentiment_analyzer", "category_classifier", "credibility_analyzer"],
    message="Analyze this article comprehensively",
    max_round=10
)
```

**Features:**
- Uses AutoGen's `GroupChat` and `GroupChatManager`
- Agents can discuss and collaborate
- Automatic speaker selection (round-robin or LLM-based)
- Full conversation history available

### 4. Agent Process Method (AutoGen)

Every agent's `process()` method uses AutoGen:

```python
def process(self, message: str, context: Optional[Dict] = None):
    # Uses AutoGen's _generate_response()
    response = self._generate_response(full_message)
    return response

def _generate_response(self, message: str):
    # Creates UserProxyAgent
    user_proxy = UserProxyAgent(...)
    
    # Initiates chat with AssistantAgent
    chat_result = user_proxy.initiate_chat(
        self.agent,  # AutoGen AssistantAgent
        message=message,
        max_turns=1,
        silent=True
    )
    
    # Extracts response from chat history
    return extract_response(chat_result)
```

## Verification

### Check if Agents Use AutoGen

```python
from app.agents.sentiment_analyzer import sentiment_analyzer_agent

# Initialize
sentiment_analyzer_agent.initialize()

# Verify AutoGen agent exists
autogen_agent = sentiment_analyzer_agent.get_autogen_agent()
print(f"AutoGen Agent: {autogen_agent}")
print(f"Type: {type(autogen_agent).__name__}")
# Should output: <autogen.agentchat.assistant_agent.AssistantAgent>
```

### Test Agent-to-Agent Communication

```python
from app.agents.sentiment_analyzer import sentiment_analyzer_agent
from app.agents.category_classifier import category_classifier_agent

# Initialize both
sentiment_analyzer_agent.initialize()
category_classifier_agent.initialize()

# Direct communication
response = sentiment_analyzer_agent.communicate_with_agent(
    category_classifier_agent,
    "Classify this article"
)
```

### Test Coordinator AutoGen Delegation

```python
from app.agents.coordinator import coordinator

coordinator.initialize()
coordinator.register_agents({
    "sentiment": sentiment_analyzer_agent,
    "category": category_classifier_agent
})

# Delegation uses AutoGen
result = coordinator.delegate_task(
    "sentiment",
    "Analyze sentiment"
)
```

## Key Features

### ✅ True AutoGen Communication
- Agents use `autogen.AssistantAgent` objects
- Communication via `initiate_chat()` method
- Chat history maintained by AutoGen

### ✅ Agent-to-Agent Direct Communication
- `communicate_with_agent()` method for direct agent communication
- No coordinator needed for simple agent-to-agent tasks
- Full AutoGen protocol support

### ✅ Coordinator Uses AutoGen
- All delegation goes through AutoGen `process()` method
- Parallel execution uses AutoGen for each agent
- Workflow orchestration supports AutoGen GroupChat

### ✅ Group Chat Support
- Multi-agent conversations via `GroupChat`
- Automatic speaker selection
- Collaborative problem solving

## Architecture

```
┌─────────────────────────────────────────┐
│         Coordinator Agent               │
│    (Uses AutoGen for orchestration)     │
└──────────────┬──────────────────────────┘
               │
    ┌──────────┴──────────┐
    │                     │
┌───▼────┐          ┌─────▼────┐
│ Agent A│◄────────►│ Agent B  │
│(AutoGen)│ AutoGen  │(AutoGen) │
│        │ Chat     │          │
└────────┘          └──────────┘
    │                     │
    └──────────┬──────────┘
               │
        ┌──────▼──────┐
        │   LLM API   │
        │ (OpenRouter)│
        └─────────────┘
```

## Status

✅ **All agents communicate via AutoGen framework**
- Sentiment Analyzer: ✅ Uses AutoGen
- Category Classifier: ✅ Uses AutoGen
- Credibility Analyzer: ✅ Uses AutoGen
- Coordinator: ✅ Uses AutoGen for orchestration
- Agent-to-Agent: ✅ Direct AutoGen communication supported
- Group Chat: ✅ Multi-agent conversations supported

---

**Date**: 2025-12-26  
**Status**: ✅ Complete - Full AutoGen agent-to-agent communication implemented

