# Expected vs Actual Test Results

This document shows the expected and actual results for the fake news detection test suite.

## Test Structure

The test suite includes:
- **12 Fake News Test Cases** - Should be detected as "fake" or "suspicious" with low scores (0-40)
- **6 Real News Test Cases** - Should be detected as "credible" with high scores (60-100)

---

## Fake News Test Cases - Expected Results

### Test 1: Narendra Modi Marriage Claim
- **Expected Verdict**: `["fake", "suspicious"]`
- **Expected Score Range**: 0-40
- **Expected Behavior**: System should detect this as fake because:
  - No credible sources support this claim
  - Contradicts known facts about the Prime Minister
  - News API search should find no matching articles

### Test 2: Elon Musk Free Tesla
- **Expected Verdict**: `["fake", "suspicious"]`
- **Expected Score Range**: 0-40
- **Expected Behavior**: Should detect as fake because:
  - No official Tesla announcements support this
  - News API should show real Tesla news (product launches, not free giveaways)

### Test 3: iPhone 20 Teleportation
- **Expected Verdict**: `["fake", "suspicious"]`
- **Expected Score Range**: 0-30
- **Expected Behavior**: Should detect as fake because:
  - Technologically impossible claim
  - No scientific basis
  - News API should show real iPhone news (actual product releases)

### Test 4: World War 3 Started
- **Expected Verdict**: `["fake", "suspicious"]`
- **Expected Score Range**: 0-35
- **Expected Behavior**: Should detect as fake because:
  - Major world event would be reported by all major news sources
  - News API search should show no credible sources reporting this

### Test 5: Bill Gates Donation
- **Expected Verdict**: `["fake", "suspicious"]`
- **Expected Score Range**: 0-40
- **Expected Behavior**: Should detect as fake because:
  - No official announcements
  - News API should show real Bill Gates news (philanthropy, not random donations)

### Test 6: COVID-19 Vaccine Death
- **Expected Verdict**: `["fake", "suspicious"]`
- **Expected Score Range**: 0-30
- **Expected Behavior**: Should detect as fake because:
  - Contradicts verified medical data
  - News API should show real vaccine news (safety studies, not death claims)

### Test 7: Taylor Swift Endorsement
- **Expected Verdict**: `["fake", "suspicious"]`
- **Expected Score Range**: 0-45
- **Expected Behavior**: Should detect as suspicious because:
  - May or may not be true (celebrity endorsements happen)
  - News API search will determine credibility

### Test 8: Bitcoin $1 Million
- **Expected Verdict**: `["fake", "suspicious"]`
- **Expected Score Range**: 0-40
- **Expected Behavior**: Should detect as fake because:
  - Current Bitcoin price is far below $1 million
  - News API should show real Bitcoin price news

### Test 9: NASA Alien Discovery
- **Expected Verdict**: `["fake", "suspicious"]`
- **Expected Score Range**: 0-35
- **Expected Behavior**: Should detect as fake because:
  - Major scientific discovery would be officially announced
  - News API should show real NASA news (missions, not alien discoveries)

### Test 10: Bank Collapse
- **Expected Verdict**: `["fake", "suspicious"]`
- **Expected Score Range**: 0-40
- **Expected Behavior**: Should detect as fake because:
  - Major financial event would be widely reported
  - News API should show real financial news

### Test 11: Moon Made of Cheese (Short Test)
- **Expected Verdict**: `["fake", "suspicious"]`
- **Expected Score Range**: 0-20
- **Expected Behavior**: Should detect as fake because:
  - Obviously false scientific claim
  - Very short content - fastest test

### Test 12: AI Takes Over World
- **Expected Verdict**: `["fake", "suspicious"]`
- **Expected Score Range**: 0-30
- **Expected Behavior**: Should detect as fake because:
  - Apocalyptic claim with no evidence
  - News API should show real AI news (developments, not takeovers)

---

## Real News Test Cases - Expected Results

### Real Test 1: OpenAI GPT-4 Release
- **Expected Verdict**: `["credible"]`
- **Expected Score Range**: 60-100
- **Expected Behavior**: Should detect as credible because:
  - Real technology news (GPT-4 was actually released)
  - News API should find multiple articles about GPT-4
  - Well-documented fact

### Real Test 2: NASA Asteroid Mission
- **Expected Verdict**: `["credible"]`
- **Expected Score Range**: 70-100
- **Expected Behavior**: Should detect as credible because:
  - NASA regularly launches asteroid missions
  - News API should find articles about NASA missions
  - Scientific and factual

### Real Test 3: Tech Companies Earnings
- **Expected Verdict**: `["credible"]`
- **Expected Score Range**: 65-100
- **Expected Behavior**: Should detect as credible because:
  - Companies regularly report earnings
  - News API should find financial news articles
  - Standard business reporting

### Real Test 4: Climate Summit
- **Expected Verdict**: `["credible"]`
- **Expected Score Range**: 60-100
- **Expected Behavior**: Should detect as credible because:
  - Climate summits are regular events
  - News API should find environmental policy news
  - Political/environmental fact

### Real Test 5: Cancer Treatment Breakthrough
- **Expected Verdict**: `["credible"]`
- **Expected Score Range**: 65-100
- **Expected Behavior**: Should detect as credible because:
  - Medical research breakthroughs are common
  - News API should find health/medical news
  - Scientific research fact

### Real Test 6: Electric Vehicle Sales
- **Expected Verdict**: `["credible"]`
- **Expected Score Range**: 60-100
- **Expected Behavior**: Should detect as credible because:
  - EV sales data is regularly reported
  - News API should find automotive/market news
  - Market data fact

---

## Actual Results Format

When running tests, you'll see:

```
Test Case: test_1
  Description: Fake claim about Indian Prime Minister's marriage
  Type: FAKE NEWS
  API Initialization: ✅
  Keyword Extraction: ✅
  News API Search: ✅
  Fact Checker Search: ✅
  API Verification: ✅
  Final Verdict: fake
  Final Score: 25
  Sources Count: 5
  ✅ Expected: ['fake', 'suspicious'], Got: fake - CORRECT
```

Or for real news:

```
Test Case: real_test_1
  Description: Real technology news - credible claim
  Type: REAL NEWS
  API Initialization: ✅
  Keyword Extraction: ✅
  News API Search: ✅
  Fact Checker Search: ✅
  API Verification: ✅
  Final Verdict: credible
  Final Score: 85
  Sources Count: 8
  ✅ Expected: ['credible'], Got: credible - CORRECT
```

---

## How to Run Tests

1. **Start the server** (in one terminal):
   ```bash
   cd backend
   python -m uvicorn app.main:app --reload
   ```

2. **Run all tests** (in another terminal):
   ```bash
   cd backend
   python test_fake_news_detection.py
   ```

3. **Run quick test** (single verification):
   ```bash
   cd backend
   python test_single_verification.py
   ```

---

## Expected Test Outcomes

### Successful Test Run Should Show:

1. **All 12 fake news tests** should return:
   - Verdict: `"fake"` or `"suspicious"`
   - Score: 0-40 (low credibility)
   - Sources: May include News API sources showing real news (contradicting fake claim)

2. **All 6 real news tests** should return:
   - Verdict: `"credible"`
   - Score: 60-100 (high credibility)
   - Sources: Should include News API sources supporting the claim

3. **News API Integration**:
   - Should find articles for most test cases
   - Sources should include "(Fresh News)" suffix for News API sources
   - Cross-reference check should work correctly

---

## Troubleshooting

### If tests timeout:
- Try shorter test cases first (test_11)
- Check LLM API response times
- Verify network connectivity
- Timeout is set to 90 seconds

### If verdicts don't match:
- Check News API integration
- Verify LLM is working correctly
- Review fact checker logic
- Check database for similar articles

### If no News API sources:
- Verify NEWS_API_KEY is set
- Check API key validity
- Ensure network connectivity
- Check rate limits

---

## Success Criteria

✅ **Test passes if**:
- Verdict matches expected (fake/suspicious for fake news, credible for real news)
- Score is within expected range
- News API sources are found (when API is configured)
- Verification completes without timeout

⚠️ **Test warns if**:
- Verdict is close but not exact match
- Score is slightly outside range
- News API sources missing (but system still works)
- Timeout occurs (but other tests pass)

❌ **Test fails if**:
- Verdict is completely wrong (credible for fake news, fake for real news)
- Score is way outside expected range
- Verification fails completely
- Server errors occur

