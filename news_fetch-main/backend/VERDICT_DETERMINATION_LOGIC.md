# Verdict Determination Logic

## Overview

The verification verdict (Credible/Suspicious/Fake) is determined based on a **credibility score** calculated from multiple verification factors. The score ranges from 0-100, and the verdict is assigned using fixed thresholds.

## Verdict Thresholds

The verdict is determined using the following simple threshold logic in `backend/app/agents/fact_checker.py`:

```python
def _determine_verdict(self, score: float) -> str:
    """Determine verdict based on score"""
    if score >= 70:
        return "credible"
    elif score >= 40:
        return "suspicious"
    else:
        return "fake"
```

### Verdict Ranges:
- **Credible**: Score ≥ 70 (70-100 points)
- **Suspicious**: Score ≥ 40 and < 70 (40-69 points)
- **Fake**: Score < 40 (0-39 points)

## Credibility Score Calculation

The credibility score is calculated by summing points from **5 verification factors**, each with a maximum point value:

### 1. Source Reputation (Max: 30 points)
- **High Authority Sources** (30 points): Reuters, BBC, CNN, AP, NY Times, Washington Post, Guardian, Bloomberg, WSJ, NPR
- **Unknown/Unverified Sources** (18 points = 30 × 0.6): Source exists but reputation cannot be fully verified
- **No Source/Unknown** (6 points = 30 × 0.2): Source information unavailable or unreliable

### 2. Cross-Reference Check (Max: 25 points)
Checks if similar articles exist from:
- **Pinecone** (internal vector database)
- **MySQL Database** (stored articles)
- **News API** (external fresh news sources - Serp API, NewsData.io)

**Scoring:**
- **3+ sources found** (25 points): Story corroborated by multiple sources
  - Bonus if News API articles found (fresh verification)
- **1-2 sources found** (15-17.5 points): Limited cross-reference
- **No sources found** (7.5 points = 25 × 0.3): Cannot cross-reference

### 3. Author Verification (Max: 15 points)
Uses AI (Groq/Gemini) to verify author credibility:
- **Verified Author** (13.5 points = 15 × 0.9): Author is known journalist with credible track record
- **Partially Verified** (9 points = 15 × 0.6): Author has some credibility indicators
- **Unverified** (6 points = 15 × 0.4): Author credibility cannot be determined
- **No Author** (4.5 points = 15 × 0.3): No author information available

### 4. Fact Consistency (Max: 20 points)
Uses AI to verify factual claims against:
- Similar articles found in database
- News API results
- Internal knowledge base

**Scoring:**
- **High Consistency** (18 points = 20 × 0.9): Claims match verified sources
- **Partial Consistency** (12 points = 20 × 0.6): Some claims verified, others unclear
- **Low Consistency** (10 points = 20 × 0.5): Claims partially match or inconsistent
- **No Verification** (10 points = 20 × 0.5): Cannot verify claims

### 5. Emotional Language Detection (Max: 10 points)
Analyzes article language for:
- Sensationalist language
- Emotional manipulation
- Clickbait patterns

**Scoring:**
- **Neutral Language** (10 points): Professional, factual language
- **Moderate Emotional Language** (6 points = 10 × 0.6): Some emotional language detected
- **High Emotional Language** (3 points = 10 × 0.3): Excessive emotional/sensationalist language

## Total Score Calculation

```python
# Step 5: Calculate overall score
total_score = sum(factor.get("score", 0) for factor in factors)
total_score = max(0, min(100, round(total_score)))  # Clamp to 0-100

# Step 6: Determine verdict
verdict = self._determine_verdict(total_score)
```

The total score is the **sum of all factor scores**, clamped between 0-100.

## Example Scenarios

### Example 1: Credible Article (Score: 85)
- Source Reputation: 30 (Reuters)
- Cross-Reference: 25 (3+ sources found)
- Author Verification: 13.5 (Verified journalist)
- Fact Consistency: 18 (High consistency)
- Language Analysis: 10 (Neutral language)
- **Total: 96.5 → Verdict: Credible** ✅

### Example 2: Suspicious Article (Score: 55)
- Source Reputation: 18 (Unknown source)
- Cross-Reference: 15 (1-2 sources found)
- Author Verification: 6 (Unverified author)
- Fact Consistency: 12 (Partial consistency)
- Language Analysis: 6 (Moderate emotional language)
- **Total: 57 → Verdict: Suspicious** ⚠️

### Example 3: Fake Article (Score: 25)
- Source Reputation: 6 (No source)
- Cross-Reference: 7.5 (No sources found)
- Author Verification: 4.5 (No author)
- Fact Consistency: 10 (Cannot verify)
- Language Analysis: 3 (High emotional language)
- **Total: 31 → Verdict: Fake** ❌

## Confidence Level

The confidence level (0-100) is calculated separately based on:
- Number of factors checked (more factors = higher confidence)
- Score consistency
- Completeness of analysis

```python
def _calculate_confidence(self, factors, score):
    factor_count = len(factors)
    if factor_count >= 5:
        base_confidence = 85
    elif factor_count >= 3:
        base_confidence = 70
    else:
        base_confidence = 50
    
    # Adjust based on score
    if score >= 80:
        confidence = min(100, base_confidence + 10)
    elif score >= 60:
        confidence = base_confidence
    else:
        confidence = max(30, base_confidence - 20)
    
    return int(confidence)
```

## Code Location

The verdict determination logic is located in:
- **File**: `backend/app/agents/fact_checker.py`
- **Function**: `_determine_verdict()` (line 973)
- **Score Calculation**: `verify()` method (line 108)
- **Factor Generation**: `_generate_verification_factors()` (line 605)

## Summary

The verdict is a **simple threshold-based classification**:
- **Credible** = High credibility (70+ points)
- **Suspicious** = Medium credibility (40-69 points)
- **Fake** = Low credibility (0-39 points)

The credibility score itself is calculated from **5 weighted factors** that assess different aspects of news credibility, with a maximum possible score of 100 points.

