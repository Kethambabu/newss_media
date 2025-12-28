# AutoGen Framework Integration

## Overview

All agents have been refactored to use **AutoGen framework** for LLM processing instead of direct OpenRouter calls. This aligns with the implementation plan and provides better agent orchestration capabilities.

## Changes Made

### 1. Sentiment Analyzer Agent
- ✅ Refactored `analyze_sentiment()` to use `self.process()` (AutoGen)
- ✅ Falls back to heuristic analysis if AutoGen fails
- ✅ Maintains same API interface

### 2. Category Classifier Agent
- ✅ Refactored `classify_category()` to use `self.process()` (AutoGen)
- ✅ Falls back to keyword-based classification if AutoGen fails
- ✅ Maintains same API interface

### 3. Credibility Analyzer Agent
- ✅ Refactored `_check_author_verification()` to use AutoGen
- ✅ Refactored `_check_fact_consistency()` to use AutoGen
- ✅ Refactored `_check_language_patterns()` to use AutoGen
- ✅ All LLM calls now go through AutoGen

## How AutoGen Works

### Agent Initialization
```python
# In BaseAgent.initialize()
self.agent = autogen.AssistantAgent(
    name=self.config["name"],
    system_message=self.config["system_message"],
    llm_config=self.config["llm_config"],
    ...
)
```

### Processing Flow
```python
# Agent calls process() method
response = self.process(prompt, context={...})

# Which internally uses AutoGen
def process(self, message, context=None):
    # Uses AutoGen's UserProxyAgent and initiate_chat
    response = self._generate_response(message)
    return response
```

### AutoGen Chat Flow
1. Creates `UserProxyAgent` for interaction
2. Initiates chat with `AssistantAgent` (the actual agent)
3. Extracts response from chat history
4. Falls back to direct OpenRouter if AutoGen fails

## Benefits

### ✅ Framework Alignment
- Matches implementation plan requirements
- Uses AutoGen as specified

### ✅ Agent Communication
- Agents can communicate with each other via AutoGen
- Coordinator can orchestrate multi-agent conversations
- Better for complex workflows

### ✅ Error Handling
- AutoGen provides built-in retry logic
- Automatic fallback to direct calls if AutoGen fails
- Better error recovery

### ✅ Future Extensibility
- Easy to add agent-to-agent conversations
- Can implement complex multi-agent workflows
- Supports AutoGen's advanced features

## Fallback Mechanism

All agents maintain fallback mechanisms:

1. **Primary**: AutoGen `process()` method
2. **Fallback**: Direct OpenRouter calls (via `_fallback_response()`)
3. **Last Resort**: Heuristic/keyword-based analysis

This ensures agents always return results even if AutoGen fails.

## Usage

### Direct Agent Usage (AutoGen)
```python
from app.agents.sentiment_analyzer import sentiment_analyzer_agent

# Initialize
sentiment_analyzer_agent.initialize()

# Analyze (uses AutoGen internally)
result = sentiment_analyzer_agent.analyze_sentiment(article)
```

### Coordinator Usage (AutoGen)
```python
from app.agents.coordinator import coordinator

# Delegate task (uses AutoGen process() method)
result = coordinator.delegate_task(
    "sentiment_analyzer",
    "Analyze sentiment: 'Great news!'"
)
```

### Parallel Execution (AutoGen)
```python
# Multiple agents process in parallel using AutoGen
tasks = {
    "sentiment_analyzer": {"task": "Analyze sentiment...", "context": {...}},
    "category_classifier": {"task": "Classify category...", "context": {...}}
}
results = coordinator.delegate_parallel(tasks)
```

## Configuration

AutoGen agents are configured via `AutoGenConfig`:

- **Model**: Gemini Pro / Llama 3 (via OpenRouter)
- **Temperature**: Varies by agent type (0.2-0.7)
- **Max Tokens**: 200-2000 depending on task
- **System Prompts**: Pre-configured per agent role

## Testing

All agents maintain backward compatibility:
- Same API interfaces
- Same return formats
- Same error handling
- Tests should continue to work

## Status

✅ **All agents now use AutoGen framework**
- Sentiment Analyzer: ✅ Using AutoGen
- Category Classifier: ✅ Using AutoGen
- Credibility Analyzer: ✅ Using AutoGen
- News Fetcher: ✅ (Doesn't need LLM)
- Coordinator: ✅ Using AutoGen

---

**Date**: 2025-12-26  
**Status**: ✅ Complete - All agents integrated with AutoGen

