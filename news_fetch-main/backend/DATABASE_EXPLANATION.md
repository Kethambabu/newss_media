# Database Setup Explanation

## Why We Need a Local MySQL Database

### Purpose of the Database

The MySQL database will store **all processed news articles and their analysis results** from the AI agents. Here's what will be stored:

## What Will Be Stored in the Database

### 1. **Articles Table** (`articles`)
Stores all news articles fetched from News APIs with their analysis results:

- **Article Information:**
  - Title, content, summary
  - Source (e.g., "Reuters", "BBC")
  - Category (Technology, Politics, Health, etc.)
  - Published date and timestamps
  - Article URL and image URL

- **Analysis Results (from AI agents):**
  - `credibility_score` (0-100) - from Credibility Analyzer Agent
  - `sentiment` (positive/neutral/negative) - from Sentiment Analyzer Agent
  - `category` - from Category Classifier Agent
  - `is_breaking` (true/false) - from Breaking News Detector Agent
  - `is_trending` (true/false) - from Trend Analyzer Agent

**Example:**
```
Article: "Tech Company Reports Record Earnings"
- credibility_score: 94
- sentiment: "positive"
- category: "Technology"
- is_breaking: true
- is_trending: false
```

### 2. **Verifications Table** (`verifications`)
Stores user verification requests when they submit URLs or text:

- Input type (URL or text)
- Input content
- Verification score (0-100)
- Verdict (credible/suspicious/fake)
- Confidence level
- Summary of analysis

**Example:**
```
User submits: "https://example.com/news-article"
Result stored:
- score: 85
- verdict: "credible"
- confidence: 87
- summary: "Article appears credible..."
```

### 3. **Verification Factors Table** (`verification_factors`)
Detailed analysis factors for each verification:

- Source Reputation (pass/warning/fail)
- Cross-Reference Check
- Author Verification
- Fact Consistency
- Emotional Language Detection
- Image Analysis

### 4. **Verification Sources Table** (`verification_sources`)
Cross-reference sources found during verification:

- Source name (e.g., "Reuters", "AP News")
- Source URL
- Match percentage

### 5. **Trends Table** (`trends`)
Stores trending topics and analytics:

- Topic name (e.g., "AI Regulation")
- Number of mentions
- Change percentage
- Sentiment
- Hot topic flag

### 6. **Categories Table** (`categories`)
Reference table for article categories:
- Technology
- Politics
- Environment
- Finance
- Health
- Sports
- etc.

### 7. **Sources Table** (`sources`)
Reference table for news sources with credibility scores:
- Source name
- Domain
- Credibility score
- Description

## Why Local Database?

### Advantages:
1. **Fast Access**: Local database = low latency
2. **Cost Effective**: No cloud database costs during development
3. **Privacy**: All data stays on your machine
4. **Easy Testing**: Can reset/clear data easily
5. **Development Speed**: No network delays during development

### For Production:
Later, you can migrate to:
- Cloud MySQL (AWS RDS, Google Cloud SQL, Azure Database)
- Managed database services
- Or keep local if it's a private/internal tool

## Data Flow

```
News APIs → News Fetcher Agent → Articles stored in MySQL
                                    ↓
                            AI Agents analyze
                                    ↓
                            Results stored in MySQL
                                    ↓
                            Frontend reads from MySQL
```

## Database Size Estimate

- **Small scale**: ~1,000 articles = ~50 MB
- **Medium scale**: ~10,000 articles = ~500 MB
- **Large scale**: ~100,000 articles = ~5 GB

## What We'll Do in Phase 1.2

1. Install MySQL server (if not already installed)
2. Create database: `news_media_db`
3. Create all tables with proper structure
4. Set up indexes for fast queries
5. Test database connection
6. Create initial data (categories, sources)

## Next Steps

After Phase 1.2, the database will be ready to:
- Store articles as they're fetched
- Store verification results
- Store trending topics
- Serve data to the frontend via API

