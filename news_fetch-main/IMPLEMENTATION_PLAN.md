# News & Media Intelligence Platform - Complete Implementation Plan

## Executive Summary

This document outlines the complete implementation plan for building an industrial-grade News & Media Intelligence Platform using AutoGen multi-agent architecture, MySQL database, Pinecone vector database, and OpenRouter (Gemini) for LLM access. The platform will integrate seamlessly with the existing React frontend.

---

## Technology Stack

### Backend
- **Framework**: FastAPI (Python)
- **Database**: MySQL 8.0+
- **Vector Database**: Pinecone
- **LLM Gateway**: OpenRouter (Gemini Pro, Gemini Pro 1.5, Llama 3)
- **Multi-Agent Framework**: AutoGen
- **Caching** (Optional): Redis (for production scaling)
- **Task Queue** (Optional): Celery (for production scaling)

### Frontend
- **Framework**: React 18.3 + TypeScript
- **UI Library**: shadcn/ui
- **State Management**: React Query (TanStack Query)
- **Real-time**: WebSocket or Server-Sent Events (SSE)

### External Services
- **News APIs**: NewsAPI.org (primary), NewsData.io (backup)
- **LLM Provider**: OpenRouter (Gemini models)

---

## System Architecture Overview

### Component Diagram
```
┌─────────────────────────────────────────────────────────────┐
│                    React Frontend                            │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  │
│  │ Dashboard│  │  Verify  │  │   Feed   │  │ Analytics│  │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘  │
└───────┼─────────────┼─────────────┼─────────────┼─────────┘
        │             │             │             │
        └─────────────┴─────────────┴─────────────┘
                      │
        ┌─────────────▼─────────────┐
        │   FastAPI Backend Server   │
        │  ┌──────────────────────┐ │
        │  │  REST API Endpoints  │ │
        │  │  WebSocket Server    │ │
        │  └───────────┬───────────┘ │
        └──────────────┼─────────────┘
                       │
        ┌──────────────▼──────────────────────────────┐
        │         AutoGen Agent System                 │
        │  ┌────────────────────────────────────────┐ │
        │  │     Coordinator Agent (Manager)        │ │
        │  └───────┬────────────────────────────────┘ │
        │          │                                    │
        │  ┌───────┴────────────────────────────────┐ │
        │  │  Specialized Agent Pool                │ │
        │  ├─────────────────────────────────────────┤ │
        │  │ • News Fetcher Agent                    │ │
        │  │ • Credibility Analyzer Agent            │ │
        │  │ • Sentiment Analyzer Agent              │ │
        │  │ • Category Classifier Agent             │ │
        │  │ • Breaking News Detector Agent          │ │
        │  │ • Trend Analyzer Agent                  │ │
        │  │ • Fact Checker Agent                    │ │
        │  │ • Source Verifier Agent                 │ │
        │  └─────────────────────────────────────────┘ │
        └──────────────────────────────────────────────┘
                       │
        ┌──────────────┴──────────────┐
        │                             │
┌───────▼────────┐          ┌─────────▼────────┐
│    MySQL       │          │    Pinecone     │
│   Database     │          │  Vector Store   │
└────────────────┘          └─────────────────┘
        │                             │
        └──────────────┬──────────────┘
                       │
        ┌──────────────▼──────────────┐
        │      OpenRouter API          │
        │   (Gemini Pro, Gemini 1.5)   │
        └──────────────────────────────┘
```

---

## Phase 1: Foundation & Infrastructure Setup

### 1.1 Project Structure Setup
**Duration**: 2-3 days

**Tasks**:
- Create backend project directory structure
- Set up Python virtual environment
- Install and configure dependencies:
  - FastAPI, Uvicorn
  - AutoGen framework
  - MySQL connector (mysql-connector-python or SQLAlchemy)
  - Pinecone client
  - OpenRouter client
  - Pydantic for data validation
  - Python-dotenv for environment variables
- Create configuration management system
- Set up logging framework
- Create requirements.txt with version pinning

**Directory Structure**:
```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app entry point
│   ├── config.py               # Configuration management
│   ├── database/
│   │   ├── __init__.py
│   │   ├── connection.py      # MySQL connection pool
│   │   └── models.py           # SQLAlchemy models
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── coordinator.py      # Main coordinator agent
│   │   ├── news_fetcher.py
│   │   ├── credibility_analyzer.py
│   │   ├── sentiment_analyzer.py
│   │   ├── category_classifier.py
│   │   ├── breaking_news_detector.py
│   │   ├── trend_analyzer.py
│   │   ├── fact_checker.py
│   │   └── source_verifier.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── news_api_client.py  # News API integration
│   │   ├── openrouter_client.py # OpenRouter integration
│   │   ├── pinecone_service.py # Pinecone operations
│   │   └── embedding_service.py # Text embedding generation
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes/
│   │   │   ├── __init__.py
│   │   │   ├── news.py         # News endpoints
│   │   │   ├── verification.py # Verification endpoints
│   │   │   ├── analytics.py    # Analytics endpoints
│   │   │   └── websocket.py    # WebSocket endpoints
│   │   └── schemas.py          # Pydantic schemas
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── logger.py
│   │   └── helpers.py
│   └── tasks/
│       ├── __init__.py
│       └── scheduler.py        # Background task scheduler
├── .env.example
├── .env
├── requirements.txt
├── README.md
└── tests/
```

### 1.2 Database Setup
**Duration**: 1-2 days

**Tasks**:
- Install and configure MySQL server (local or cloud)
- Create database schema:
  - `articles` table
  - `verifications` table
  - `verification_factors` table
  - `verification_sources` table
  - `trends` table
  - `categories` table (reference)
  - `sources` table (reference)
- Create indexes for performance optimization
- Set up database connection pooling
- Create migration scripts
- Set up database backup strategy

**Key Tables**:
- **articles**: Store all news articles with analysis results
- **verifications**: Store user verification requests and results
- **verification_factors**: Store detailed analysis factors
- **verification_sources**: Store cross-reference sources
- **trends**: Store trending topics and analytics
- **categories**: Reference table for article categories
- **sources**: Reference table for news sources

### 1.3 Pinecone Vector Database Setup
**Duration**: 1 day

**Tasks**:
- Create Pinecone account and get API key
- Create Pinecone index with appropriate configuration:
  - Dimension: 768 (for Gemini embeddings) or 1536 (for OpenAI)
  - Metric: cosine similarity
  - Index type: serverless (recommended)
- Set up Pinecone client connection
- Create namespace strategy:
  - `articles` namespace for article embeddings
  - `verifications` namespace for verification queries
- Test connection and basic operations

### 1.4 OpenRouter Integration Setup
**Duration**: 1 day

**Tasks**:
- Create OpenRouter account and get API key
- Configure model selection:
  - Gemini Pro for general tasks
  - Gemini Pro 1.5 for complex analysis
  - Llama 3 as fallback option
- Set up API client with retry logic
- Implement rate limiting
- Create prompt templates for each agent type
- Test API connectivity

### 1.5 Environment Configuration
**Duration**: 0.5 days

**Tasks**:
- Create `.env` file structure:
  - MySQL connection strings
  - Pinecone API key and environment
  - OpenRouter API key
  - News API keys (NewsAPI.org, NewsData.io)
  - Server configuration (host, port)
  - CORS settings
- Create `.env.example` template
- Set up environment variable validation
- Document all required environment variables

---

## Phase 2: Core Agent Development

### 2.1 AutoGen Framework Setup
**Duration**: 2-3 days

**Tasks**:
- Install and configure AutoGen
- Set up agent configuration:
  - LLM configuration for each agent
  - Temperature settings per agent type
  - Max tokens per agent
  - System prompts for each agent
- Create agent base class with common functionality
- Implement agent communication protocol
- Set up agent orchestration framework
- Create agent error handling and retry logic

### 2.2 News Fetcher Agent
**Duration**: 2 days

**Tasks**:
- Integrate NewsAPI.org client
- Implement article fetching logic:
  - Fetch latest articles
  - Filter by category
  - Handle pagination
  - Rate limit management
- Create article normalization function:
  - Standardize article format
  - Extract metadata (title, content, source, image, timestamp)
  - Clean and preprocess content
- Implement duplicate detection (using Pinecone)
- Create article storage logic (MySQL)
- Add error handling for API failures
- Implement fallback to NewsData.io if NewsAPI fails

**Output**: Normalized article objects matching frontend schema

### 2.3 Credibility Analyzer Agent
**Duration**: 3-4 days

**Tasks**:
- Design credibility scoring algorithm:
  - Source reputation check (0-30 points)
  - Cross-reference verification (0-25 points)
  - Author verification (0-15 points)
  - Fact consistency (0-20 points)
  - Language analysis (0-10 points)
- Implement source reputation database lookup
- Create cross-reference search using Pinecone:
  - Generate article embedding
  - Search similar articles
  - Calculate similarity scores
- Integrate with Gemini Pro 1.5 for:
  - Fact consistency analysis
  - Language pattern detection
  - Author credibility assessment
- Generate credibility score (0-100)
- Create detailed analysis report with factors
- Store results in MySQL

**Output**: Credibility score and detailed factors

### 2.4 Sentiment Analyzer Agent
**Duration**: 2 days

**Tasks**:
- Design sentiment analysis prompt for Gemini Pro
- Implement sentiment classification:
  - Positive sentiment detection
  - Neutral sentiment detection
  - Negative sentiment detection
- Calculate sentiment confidence score
- Extract emotional indicators
- Handle mixed sentiments
- Store sentiment results in MySQL

**Output**: Sentiment label (positive/neutral/negative) and confidence

### 2.5 Category Classifier Agent
**Duration**: 2 days

**Tasks**:
- Define category taxonomy:
  - Technology
  - Politics
  - Environment
  - Finance
  - Health
  - Sports
  - Entertainment
  - Science
  - Education
  - Other
- Create classification prompt for Gemini Pro
- Implement multi-label classification support
- Calculate category confidence scores
- Handle articles with multiple categories
- Store category assignments in MySQL

**Output**: Primary category and optional secondary categories

### 2.6 Breaking News Detector Agent
**Duration**: 2-3 days

**Tasks**:
- Design breaking news detection algorithm:
  - Recency check (published within last 30 minutes)
  - Source authority check
  - Content urgency indicators
  - Social media amplification check
- Implement priority scoring:
  - Critical: Government, disasters, major events
  - High: Business, technology, health
  - Medium: General news
- Create real-time detection logic
- Generate breaking news alerts
- Store breaking news flags in MySQL
- Implement notification system

**Output**: Breaking news flag and priority level

### 2.7 Trend Analyzer Agent
**Duration**: 3-4 days

**Tasks**:
- Implement topic extraction using Gemini:
  - Extract key topics from articles
  - Identify named entities
  - Group similar topics
- Create trend calculation algorithm:
  - Count mentions over time windows
  - Calculate trend velocity (rate of increase)
  - Identify hot topics (rapid growth)
- Use Pinecone for topic clustering:
  - Generate topic embeddings
  - Cluster similar topics
  - Track topic evolution
- Calculate sentiment per topic
- Store trends in MySQL
- Update trends table periodically

**Output**: Trending topics with mention counts and sentiment

### 2.8 Fact Checker Agent (for Verification)
**Duration**: 3-4 days

**Tasks**:
- Design comprehensive fact-checking workflow:
  - Extract claims from input text/URL
  - Search for similar claims in database
  - Cross-reference with multiple sources
  - Verify factual accuracy
- Implement deep analysis using Gemini Pro 1.5:
  - Claim extraction
  - Fact verification
  - Source credibility assessment
  - Generate detailed verification report
- Use Pinecone for semantic search:
  - Find similar verified articles
  - Cross-reference claims
  - Identify conflicting information
- **News API Integration (Enhanced)**:
  - Extract keywords from claims using NLP
  - Search external News APIs (NewsAPI.org, NewsData.io) for fresh articles
  - Cross-reference recent claims against real-time news sources
  - Handle cases where pretrained LLMs lack knowledge of recent events
  - Graceful fallback if News API fails (non-breaking)
- Generate verification factors:
  - Source Reputation
  - Cross-Reference Check (includes News API sources)
  - Author Verification
  - Fact Consistency
  - Emotional Language Detection
  - Image Analysis (if applicable)
- Calculate overall verification score
- Store verification results in MySQL

**Output**: Complete verification result matching frontend schema

**Note**: The Fact Checker now searches both internal database (Pinecone/MySQL) and external News APIs to verify recent claims that may not exist in the pretrained LLM knowledge base. This ensures accurate fact-checking for current events and breaking news.

### 2.9 Source Verifier Agent
**Duration**: 2 days

**Tasks**:
- Create source reputation database:
  - Known credible sources list
  - Source credibility scores
  - Source categories
- Implement domain verification:
  - Check domain authenticity
  - Verify SSL certificates
  - Check domain age
- Integrate with fact-checking databases (optional)
- Verify author credentials (if available)
- Store source information in MySQL

**Output**: Source credibility assessment

### 2.10 Coordinator Agent (Orchestrator)
**Duration**: 3-4 days

**Tasks**:
- Design agent orchestration workflow:
  - Task distribution
  - Parallel agent execution
  - Result aggregation
  - Error handling
- Implement coordination logic:
  - Route tasks to appropriate agents
  - Manage agent dependencies
  - Handle agent failures
  - Aggregate results
- Create workflow for different scenarios:
  - New article processing workflow
  - User verification request workflow
  - Batch processing workflow
  - Real-time update workflow
- Implement result caching strategy
- Add monitoring and logging

**Output**: Orchestrated agent system

---

## Phase 3: API Development

### 3.1 API Schema Design
**Duration**: 1 day

**Tasks**:
- Define Pydantic models matching frontend interfaces:
  - Article schema
  - VerificationResult schema
  - StatsCards schema
  - TrendChart schema
  - SentimentAnalysis schema
  - CategoryDistribution schema
  - TrendingTopics schema
  - BreakingNews schema
- Create request/response models
- Add validation rules
- Document all schemas

### 3.2 News Feed Endpoints
**Duration**: 2 days

**Tasks**:
- **GET /api/v1/news/feed**
  - Query parameters: category, limit, offset, sort, credibility_min, sentiment
  - Fetch articles from MySQL
  - Apply filters and sorting
  - Return paginated results
  - Match frontend NewsCard interface
- **GET /api/v1/news/{article_id}**
  - Fetch single article details
  - Include all analysis results
- **GET /api/v1/news/search**
  - Implement semantic search using Pinecone
  - Return relevant articles
- Add caching layer (optional Redis)
- Implement rate limiting
- Add error handling

### 3.3 Verification Endpoints
**Duration**: 2 days

**Tasks**:
- **POST /api/v1/news/verify**
  - Accept URL or text input
  - Trigger verification workflow:
    1. If URL: News Fetcher Agent extracts content
    2. Fact Checker Agent analyzes
    3. Credibility Analyzer Agent scores
    4. Source Verifier Agent validates
    5. Coordinator aggregates results
  - Return VerificationResult matching frontend schema
  - Store verification in database
- **GET /api/v1/news/verify/{verification_id}**
  - Retrieve past verification results
- Add request validation
- Implement timeout handling
- Add progress tracking (optional)

### 3.4 Breaking News Endpoints
**Duration**: 1 day

**Tasks**:
- **GET /api/v1/news/breaking**
  - Fetch breaking news articles
  - Filter by priority (critical/high/medium)
  - Sort by recency
  - Return BreakingNewsPriority format
- **GET /api/v1/news/breaking/latest**
  - Get latest breaking news (last 1 hour)
- Add real-time updates capability

### 3.5 Analytics Endpoints
**Duration**: 2-3 days

**Tasks**:
- **GET /api/v1/analytics/stats**
  - Calculate dashboard statistics:
    - Total articles analyzed
    - High credibility count
    - Fake news detected count
    - Trending topics count
  - Calculate percentage changes
  - Return StatsCards format
- **GET /api/v1/analytics/trends**
  - Fetch trending topics
  - Include mention counts and sentiment
  - Return TrendingTopics format
- **GET /api/v1/analytics/sentiment**
  - Calculate overall sentiment distribution
  - Sentiment by topic breakdown
  - Return SentimentAnalysis format
- **GET /api/v1/analytics/categories**
  - Calculate category distribution
  - Return CategoryDistribution format
- **GET /api/v1/analytics/trend-chart**
  - Generate time-series data for trend chart
  - Aggregate by time periods (hourly/daily)
  - Return TrendChart data format
- Optimize queries for performance
- Add caching for analytics data

### 3.6 WebSocket/SSE Implementation
**Duration**: 2 days

**Tasks**:
- **WebSocket /ws/news/stream**
  - Real-time news updates
  - Push new articles as they're processed
  - Push breaking news alerts
  - Handle connection management
  - Implement reconnection logic
- Alternative: Server-Sent Events (SSE)
  - Simpler implementation
  - One-way communication (server to client)
- Add authentication (if needed)
- Handle multiple client connections
- Implement message queuing

### 3.7 API Documentation
**Duration**: 1 day

**Tasks**:
- Set up Swagger/OpenAPI documentation
- Document all endpoints
- Add request/response examples
- Document error codes
- Add authentication documentation (if applicable)

---

## Phase 4: Background Processing & Automation

### 4.1 News Fetching Scheduler
**Duration**: 2 days

**Tasks**:
- Implement scheduled news fetching:
  - Fetch every 5-10 minutes
  - Fetch from multiple sources
  - Handle API rate limits
- Create background task system:
  - Use FastAPI BackgroundTasks or APScheduler
  - Process articles asynchronously
  - Queue processing if needed
- Implement duplicate detection:
  - Check Pinecone for similar articles
  - Skip if duplicate found
- Add error handling and retry logic
- Log all fetching activities

### 4.2 Article Processing Pipeline
**Duration**: 3-4 days

**Tasks**:
- Design processing workflow:
  1. Fetch article
  2. Check for duplicates (Pinecone)
  3. Generate embedding and store in Pinecone
  4. Process through all agents in parallel:
     - Credibility Analyzer
     - Sentiment Analyzer
     - Category Classifier
     - Breaking News Detector
  5. Aggregate results
  6. Store in MySQL
  7. Update trends
  8. Push to frontend (WebSocket)
- Implement parallel processing
- Add progress tracking
- Handle processing failures
- Implement retry mechanism

### 4.3 Trend Update Scheduler
**Duration**: 2 days

**Tasks**:
- Implement periodic trend calculation:
  - Run every 15-30 minutes
  - Analyze last 24 hours of articles
  - Calculate trending topics
  - Update trends table
- Use Trend Analyzer Agent
- Calculate mention counts and velocities
- Identify hot topics
- Update frontend via WebSocket

### 4.4 Database Maintenance Tasks
**Duration**: 1 day

**Tasks**:
- Implement data cleanup:
  - Archive old articles (optional)
  - Clean up old verification records
  - Optimize database tables
- Create maintenance scripts
- Schedule periodic maintenance

---

## Phase 5: Frontend Integration

