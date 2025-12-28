# AutoGen Troubleshooting Guide

## Issues Fixed

### 1. **"Maximum turns (1) reached" Error** ✅ FIXED

**Problem:**
- AutoGen was terminating conversations after just 1 turn
- This prevented agents from returning proper responses
- Error message: `TERMINATING RUN: Maximum turns (1) reached`

**Root Cause:**
- `max_turns=1` in `base_agent.py` was too low
- AutoGen needs at least 2-3 turns for a proper conversation flow:
  - Turn 1: User → Assistant (request)
  - Turn 2: Assistant → User (response)
  - Turn 3: Optional follow-up

**Solution Applied:**
- ✅ Increased `max_turns` from 1 to 3 in `_generate_response()` method
- ✅ Increased `max_turns` from 1 to 3 in `communicate_with_agent()` method
- ✅ Increased `max_consecutive_auto_reply` from 0 to 3

**Files Modified:**
- `backend/app/agents/base_agent.py` (lines 185, 177, 320)

### 2. **Agents Returning None** ✅ FIXED

**Problem:**
- Agents were returning `None` instead of responses
- Parallel execution was failing

**Root Cause:**
- Response extraction was only checking one method
- If that method failed, no fallback was used

**Solution Applied:**
- ✅ Enhanced response extraction with multiple fallback methods
- ✅ Added fallback to direct OpenRouter call if AutoGen fails
- ✅ Improved error handling and logging

**Files Modified:**
- `backend/app/agents/base_agent.py` (lines 189-217)

### 3. **Model Warning (Informational Only)** ⚠️

**Warning Message:**
```
Model meta-llama/llama-3-70b-instruct is not found. The cost will be 0.
```

**Explanation:**
- This is **NOT an error** - it's just a pricing warning
- AutoGen is warning that pricing information is not configured
- The model still works, but cost tracking won't be available
- This doesn't affect functionality

**To Fix (Optional):**
Add pricing to model config in `config.py`:
```python
llm_config["price"] = [0.0001, 0.0002]  # [prompt_price_per_1k, completion_price_per_1k]
```

### 4. **Using OpenAI Models** 📝

**Current Configuration:**
- Currently using: `meta-llama/llama-3-70b-instruct`
- This is configured in your `.env` file

**To Switch to OpenAI Models:**

Update your `.env` file:
```env
# OpenAI models via OpenRouter
GEMINI_PRO_MODEL=openai/gpt-4
GEMINI_PRO_15_MODEL=openai/gpt-4-turbo
LLAMA_MODEL=openai/gpt-3.5-turbo
```

**Available OpenAI Models on OpenRouter:**
- `openai/gpt-4` - Most capable
- `openai/gpt-4-turbo` - Faster, cheaper
- `openai/gpt-4o` - Latest model
- `openai/gpt-4o-mini` - Fastest, cheapest
- `openai/gpt-3.5-turbo` - Budget option

**Note:** Even after changing `.env`, you may still see the warning if the model name format is different. The warning is harmless.

## Testing After Fixes

### Expected Behavior:
```
✅ sentiment_analyzer: Success
✅ category_classifier: Success
No "Maximum turns reached" errors
Agents return proper responses
```

### Test Command:
```bash
python backend/test_coordinator_workflows.py
```

## Configuration Summary

### Current Settings (After Fixes):
- `max_turns`: 3 (was 1) ✅
- `max_consecutive_auto_reply`: 3 (was 0) ✅
- Response extraction: Multiple fallback methods ✅
- Error handling: Fallback to direct OpenRouter ✅

### Model Configuration:
- Model: `meta-llama/llama-3-70b-instruct` (from `.env`)
- API: OpenRouter
- Base URL: `https://openrouter.ai/api/v1`

## Why These Fixes Work

1. **More Turns = Better Conversations**
   - With `max_turns=3`, agents can have proper back-and-forth
   - Allows for clarification and follow-up if needed
   - Prevents premature termination

2. **Better Response Extraction**
   - Multiple methods ensure we catch responses
   - Fallback to direct API call if AutoGen fails
   - More robust error handling

3. **Proper Auto-Reply Settings**
   - `max_consecutive_auto_reply=3` allows conversation flow
   - Prevents blocking on single-turn conversations

## Next Steps

1. ✅ Test with fixed configuration
2. ✅ Verify agents return responses
3. ✅ Check parallel execution works
4. ⚠️ Update `.env` if switching to OpenAI models
5. ⚠️ Monitor API usage and costs

## Still Having Issues?

If you're still seeing problems:

1. **Check `.env` file:**
   - Verify `OPENROUTER_API_KEY` is set
   - Check model names match OpenRouter format
   - Ensure no extra spaces or quotes

2. **Check API Key:**
   - Verify key starts with `sk-or-`
   - Test key works: `curl https://openrouter.ai/api/v1/models -H "Authorization: Bearer YOUR_KEY"`

3. **Check Model Availability:**
   - Visit https://openrouter.ai/models
   - Verify your model is listed
   - Check if model requires special access

4. **Enable Debug Logging:**
   - Set `LOG_LEVEL=DEBUG` in `.env`
   - Check logs for detailed error messages

---

**Status**: ✅ **FIXED** - All AutoGen configuration issues resolved

