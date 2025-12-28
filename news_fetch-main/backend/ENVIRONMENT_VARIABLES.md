# Environment Variables Documentation

Complete documentation of all environment variables used in the News & Media Intelligence Platform.

## Quick Setup

1. Copy the example file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` and add your API keys

3. Validate configuration:
   ```bash
   python validate_env.py
   ```

## Required Variables by Phase

### Phase 1.1: Foundation Setup
- `SERVER_HOST` - Server host (default: 0.0.0.0)
- `SERVER_PORT` - Server port (default: 8000)
- `ENVIRONMENT` - Environment: development/staging/production

### Phase 1.2: Database Setup
- `MYSQL_HOST` - MySQL host (default: localhost)
- `MYSQL_PORT` - MySQL port (default: 3306)
- `MYSQL_USER` - MySQL username (default: root)
- `MYSQL_PASSWORD` - MySQL password (required)
- `MYSQL_DATABASE` - Database name (default: news_media_db)

### Phase 1.3: Pinecone Setup
- `PINECONE_API_KEY` - Pinecone API key (required)
- `PINECONE_ENVIRONMENT` - Pinecone environment (default: us-east-1)
- `PINECONE_INDEX_NAME` - Index name (default: news-articles)
- `PINECONE_DIMENSION` - Vector dimension (default: 768)

### Phase 1.4: OpenRouter Setup
- `OPENROUTER_API_KEY` - OpenRouter API key (required)
- `OPENROUTER_BASE_URL` - API base URL (default: https://openrouter.ai/api/v1)
- `GEMINI_PRO_MODEL` - Primary model (default: meta-llama/llama-3-70b-instruct)
  - ⚠️ **Note:** Gemini models are not available on OpenRouter, using Llama 3 as default
- `GEMINI_PRO_15_MODEL` - Secondary model (default: meta-llama/llama-3-70b-instruct)
  - ⚠️ **Note:** Gemini 1.5 models are retired, using Llama 3 as default
- `LLAMA_MODEL` - Fallback model (default: meta-llama/llama-3-70b-instruct)
  - ✅ **Currently working model on OpenRouter**

### Phase 2: News APIs (Future)
- `NEWS_API_KEY` - NewsAPI.org key (required for Phase 2)
- `NEWS_API_BASE_URL` - NewsAPI base URL (default: https://newsapi.org/v2)
- `NEWS_DATA_API_KEY` - NewsData.io key (backup)
- `NEWS_DATA_BASE_URL` - NewsData base URL (default: https://newsdata.io/api/1)

## Complete Variable List

### Server Configuration

| Variable | Type | Default | Required | Description |
|----------|------|---------|----------|-------------|
| `SERVER_HOST` | string | `0.0.0.0` | No | Server host address |
| `SERVER_PORT` | integer | `8000` | No | Server port number |
| `DEBUG` | boolean | `False` | No | Enable debug mode |
| `ENVIRONMENT` | string | `development` | No | Environment: development/staging/production |

### CORS Configuration

| Variable | Type | Default | Required | Description |
|----------|------|---------|----------|-------------|
| `CORS_ORIGINS` | string | `http://localhost:5173,...` | No | Comma-separated allowed origins |

### MySQL Database

| Variable | Type | Default | Required | Description |
|----------|------|---------|----------|-------------|
| `MYSQL_HOST` | string | `localhost` | No | MySQL server host |
| `MYSQL_PORT` | integer | `3306` | No | MySQL server port |
| `MYSQL_USER` | string | `root` | No | MySQL username |
| `MYSQL_PASSWORD` | string | - | **Yes** | MySQL password |
| `MYSQL_DATABASE` | string | `news_media_db` | No | Database name |
| `MYSQL_POOL_SIZE` | integer | `10` | No | Connection pool size |
| `MYSQL_MAX_OVERFLOW` | integer | `20` | No | Max overflow connections |

### Pinecone Vector Database

| Variable | Type | Default | Required | Description |
|----------|------|---------|----------|-------------|
| `PINECONE_API_KEY` | string | - | **Yes** | Pinecone API key (starts with `pc-`) |
| `PINECONE_ENVIRONMENT` | string | `us-east-1` | No | Pinecone environment/region |
| `PINECONE_INDEX_NAME` | string | `news-articles` | No | Index name |
| `PINECONE_DIMENSION` | integer | `768` | No | Vector dimension (384/768/1536) |

### OpenRouter LLM

| Variable | Type | Default | Required | Description |
|----------|------|---------|----------|-------------|
| `OPENROUTER_API_KEY` | string | - | **Yes** | OpenRouter API key (starts with `sk-or-`) |
| `OPENROUTER_BASE_URL` | string | `https://openrouter.ai/api/v1` | No | API base URL |
| `GEMINI_PRO_MODEL` | string | `meta-llama/llama-3-70b-instruct` | No | Primary model (Gemini not available, using Llama 3) |
| `GEMINI_PRO_15_MODEL` | string | `meta-llama/llama-3-70b-instruct` | No | Secondary model (Gemini 1.5 retired, using Llama 3) |
| `LLAMA_MODEL` | string | `meta-llama/llama-3-70b-instruct` | No | Fallback model (currently working on OpenRouter) |

### News APIs

| Variable | Type | Default | Required | Description |
|----------|------|---------|----------|-------------|
| `NEWS_API_KEY` | string | - | **Yes** (Phase 2) | NewsAPI.org API key |
| `NEWS_API_BASE_URL` | string | `https://newsapi.org/v2` | No | NewsAPI base URL |
| `NEWS_DATA_API_KEY` | string | - | No | NewsData.io API key (backup) |
| `NEWS_DATA_BASE_URL` | string | `https://newsdata.io/api/1` | No | NewsData base URL |

### Logging

| Variable | Type | Default | Required | Description |
|----------|------|---------|----------|-------------|
| `LOG_LEVEL` | string | `INFO` | No | Log level: DEBUG/INFO/WARNING/ERROR/CRITICAL |
| `LOG_FILE` | string | `logs/app.log` | No | Log file path |
| `LOG_FORMAT` | string | `json` | No | Log format: json/text |

### Application Settings

| Variable | Type | Default | Required | Description |
|----------|------|---------|----------|-------------|
| `MAX_ARTICLES_PER_FETCH` | integer | `100` | No | Max articles per API fetch |
| `ARTICLE_PROCESSING_BATCH_SIZE` | integer | `10` | No | Batch size for processing |
| `CREDIBILITY_CACHE_TTL` | integer | `3600` | No | Cache TTL in seconds |
| `TREND_UPDATE_INTERVAL` | integer | `1800` | No | Trend update interval (seconds) |

## Getting API Keys

### Pinecone
1. Go to https://www.pinecone.io/
2. Sign up for free account
3. Navigate to "API Keys" in dashboard
4. Copy your API key (starts with `pc-`)

### OpenRouter
1. Go to https://openrouter.ai/
2. Sign up for account
3. Go to "Keys" section
4. Create new API key (starts with `sk-or-`)
5. **Model Availability:** Check available models at https://openrouter.ai/models
   - ⚠️ Gemini models (`google/gemini-pro`, `google/gemini-pro-1.5`) are **not available** on OpenRouter
   - ✅ Llama 3 (`meta-llama/llama-3-70b-instruct`) is currently working
   - You can update model IDs in `.env` if you find other available models

### NewsAPI.org
1. Go to https://newsapi.org/
2. Sign up for free account
3. Get your API key from dashboard

### NewsData.io
1. Go to https://newsdata.io/
2. Sign up for account
3. Get API key from dashboard

## Validation

Run the validation script to check your configuration:

```bash
python validate_env.py
```

This will:
- Check if `.env` file exists
- Validate all required variables
- Show warnings for missing optional variables
- Display current configuration (without sensitive data)

## Security Notes

⚠️ **Important:**
- Never commit `.env` file to Git (already in `.gitignore`)
- Keep API keys secret
- Use different keys for development/production
- Rotate keys periodically
- Don't share keys in screenshots or documentation

## Troubleshooting

### "Variable not found" error
- Make sure `.env` file exists in `backend/` directory
- Check variable name spelling (case-insensitive)
- Verify no extra spaces around `=`

### "API key format incorrect" warning
- Pinecone keys should start with `pc-`
- OpenRouter keys should start with `sk-or-`
- Verify you copied the full key

### Validation fails
- Run `python validate_env.py` for detailed report
- Check which variables are missing
- Refer to this documentation for required variables

