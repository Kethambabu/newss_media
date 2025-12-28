# Phase 2.2: News Fetcher Agent - Manual Testing Guide

## Overview

This guide explains how to manually test the News Fetcher Agent implementation.

## Prerequisites

1. ✅ NewsAPI.org API key OR NewsData.io API key configured in `.env`
2. ✅ MySQL database set up and running
3. ✅ Pinecone configured (optional, for duplicate detection)
4. ✅ OpenRouter configured (for embeddings)

## Quick Test

Run the automated test script:

```powershell
cd backend
python test_news_fetcher.py
```

## Manual Testing Steps

### Test 1: NewsAPI Client

```python
from app.services.news_api_client import news_api_client

# Initialize client
news_api_client.initialize()

# Fetch articles
articles = news_api_client.fetch_latest(category="technology", limit=5)

print(f"Fetched {len(articles)} articles")
for article in articles:
    print(f"  - {article.get('title', 'N/A')[:60]}...")
```

**Expected Result:**
- Client initializes successfully
- Articles are fetched from NewsAPI
- Articles contain title, source, content, etc.

### Test 2: NewsData.io Client (Fallback)

```python
from app.services.news_data_client import news_data_client

# Initialize client
news_data_client.initialize()

# Fetch articles
articles = news_data_client.fetch_latest(category="technology", limit=5)

print(f"Fetched {len(articles)} articles from NewsData.io")
```

**Expected Result:**
- Client initializes successfully
- Articles are fetched from NewsData.io
- Format is different from NewsAPI but normalized

### Test 3: News Fetcher Agent - Fetch Articles

```python
from app.agents.news_fetcher import NewsFetcherAgent

# Create and initialize agent
agent = NewsFetcherAgent()
agent.initialize()

# Fetch articles
articles = agent.fetch_articles(category="technology", limit=5)

print(f"Fetched {len(articles)} normalized articles")
for article in articles:
    print(f"Title: {article.get('title', 'N/A')}")
    print(f"Source: {article.get('source', 'N/A')}")
    print(f"Summary: {article.get('summary', 'N/A')[:100]}...")
    print()
```

**Expected Result:**
- Articles are fetched and normalized
- All articles have consistent format
- Metadata is extracted correctly

### Test 4: Article Normalization

```python
from app.agents.news_fetcher import NewsFetcherAgent

agent = NewsFetcherAgent()
agent.initialize()

# Fetch raw articles
raw_articles = agent.news_api.fetch_latest(limit=1)

if raw_articles:
    # Normalize
    normalized = agent._normalize_newsapi_article(raw_articles[0])
    
    print("Normalized article:")
    print(f"  Title: {normalized.get('title')}")
    print(f"  Source: {normalized.get('source')}")
    print(f"  Summary: {normalized.get('summary')[:100]}...")
    print(f"  Published: {normalized.get('published_at')}")
    print(f"  URL: {normalized.get('article_url')}")
```

**Expected Result:**
- Article is normalized to standard format
- HTML tags removed
- Dates parsed correctly
- All fields populated

### Test 5: Duplicate Detection

```python
from app.agents.news_fetcher import NewsFetcherAgent

agent = NewsFetcherAgent()
agent.initialize()

# Fetch an article
articles = agent.fetch_articles(limit=1)

if articles:
    article = articles[0]
    
    # Check for duplicate
    duplicate = agent.check_duplicate(article)
    
    if duplicate:
        print(f"Duplicate found with score: {duplicate.get('score')}")
        print(f"Similar article: {duplicate.get('metadata', {}).get('title', 'N/A')}")
    else:
        print("No duplicate found (this is normal for new articles)")
```

**Expected Result:**
- Duplicate detection works (if Pinecone is configured)
- Returns duplicate article if similarity > 95%
- Returns None if no duplicate

### Test 6: Article Storage

```python
from app.agents.news_fetcher import NewsFetcherAgent

agent = NewsFetcherAgent()
agent.initialize()

# Fetch and store an article
articles = agent.fetch_articles(limit=1)

if articles:
    article_id = agent.store_article(articles[0])
    
    if article_id:
        print(f"Article stored successfully: {article_id}")
        
        # Verify in database
        from app.database.connection import get_db
        from app.database.models import Article
        
        with get_db() as db:
            stored = db.query(Article).filter(Article.id == article_id).first()
            if stored:
                print(f"Verified in database: {stored.title[:50]}...")
    else:
        print("Storage failed (check MySQL connection)")
```

**Expected Result:**
- Article is stored in MySQL
- Article ID is returned
- Can be retrieved from database

### Test 7: Full Process (Fetch + Process + Store)

```python
from app.agents.news_fetcher import NewsFetcherAgent

agent = NewsFetcherAgent()
agent.initialize()

# Process and store articles
results = agent.process_and_store(
    category="technology",
    limit=5,
    skip_duplicates=True
)

print("Processing Results:")
print(f"  Fetched: {results['fetched']}")
print(f"  Stored: {results['stored']}")
print(f"  Duplicates: {results['duplicates']}")
print(f"  Errors: {results['errors']}")
print(f"  Article IDs: {results['article_ids']}")
```

**Expected Result:**
- Articles are fetched
- Duplicates are detected and skipped
- New articles are stored
- Results dictionary shows counts

### Test 8: Fallback to NewsData.io

```python
from app.agents.news_fetcher import NewsFetcherAgent

agent = NewsFetcherAgent()
agent.initialize()

# Temporarily disable NewsAPI to test fallback
original_key = agent.news_api.api_key
agent.news_api.api_key = "invalid_key"

# Fetch (should use NewsData.io)
articles = agent.fetch_articles(limit=3, use_fallback=True)

print(f"Fetched {len(articles)} articles using fallback")

# Restore key
agent.news_api.api_key = original_key
```

**Expected Result:**
- Falls back to NewsData.io when NewsAPI fails
- Articles are still normalized correctly
- No errors thrown

## Testing Different Categories

```python
from app.agents.news_fetcher import NewsFetcherAgent

agent = NewsFetcherAgent()
agent.initialize()

categories = ["technology", "business", "health", "science"]

for category in categories:
    articles = agent.fetch_articles(category=category, limit=3)
    print(f"{category}: {len(articles)} articles")
```

## Testing Pagination

```python
from app.services.news_api_client import news_api_client

news_api_client.initialize()

# Fetch first page
page1 = news_api_client.fetch_articles(page=1, page_size=10)
print(f"Page 1: {len(page1.get('articles', []))} articles")

# Fetch second page
page2 = news_api_client.fetch_articles(page=2, page_size=10)
print(f"Page 2: {len(page2.get('articles', []))} articles")
```

## Common Issues and Solutions

### Issue: "No articles fetched"
**Solutions:**
- Check API key is valid
- Verify API key has credits/quota
- Check network connectivity
- Try different category
- Check API rate limits

### Issue: "Duplicate detection not working"
**Solutions:**
- Verify Pinecone is configured
- Check Pinecone API key
- Ensure embedding service is working
- Check Pinecone index exists

### Issue: "Article storage failed"
**Solutions:**
- Check MySQL connection
- Verify database exists
- Check table schema is correct
- Verify database credentials

### Issue: "Rate limit exceeded"
**Solutions:**
- Wait a few minutes
- Reduce number of articles fetched
- Check API quota/limits
- Use NewsData.io as fallback

## Verification Checklist

- [ ] NewsAPI client can fetch articles
- [ ] NewsData.io client can fetch articles (fallback)
- [ ] Articles are normalized correctly
- [ ] Duplicate detection works
- [ ] Articles are stored in MySQL
- [ ] Embeddings are stored in Pinecone
- [ ] Fallback mechanism works
- [ ] Error handling works
- [ ] Rate limiting works
- [ ] Pagination works

## Expected Output Format

Normalized articles should have this structure:

```python
{
    "title": "Article Title",
    "source": "Source Name",
    "category": "Technology",  # Optional
    "content": "Full article content...",
    "summary": "Article summary...",
    "image_url": "https://...",
    "article_url": "https://...",
    "published_at": datetime object,
    "author": "Author Name"  # Optional
}
```

## Next Steps

After Phase 2.2 is verified:
1. Proceed to Phase 2.3: Credibility Analyzer Agent
2. Integrate with other agents
3. Set up scheduled fetching

