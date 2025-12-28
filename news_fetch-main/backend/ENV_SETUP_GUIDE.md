# Environment Variables Setup Guide

## Where to Put Your API Keys

All API keys and configuration should be stored in a `.env` file in the `backend` directory.

## Step-by-Step Setup

### 1. Create .env File

Create a file named `.env` in the `backend` directory:

```
backend/
├── .env          ← Create this file
├── app/
├── database/
└── ...
```

### 2. Add Your API Keys

Copy this template into your `.env` file and fill in your actual API keys:

```env
# ============================================
# Server Configuration
# ============================================
SERVER_HOST=0.0.0.0
SERVER_PORT=8000
DEBUG=True
ENVIRONMENT=development

# ============================================
# MySQL Database (Phase 1.2)
# ============================================
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password
MYSQL_DATABASE=news_media_db

# ============================================
# Pinecone Vector Database (Phase 1.3)
# ============================================
# Get your API key from: https://www.pinecone.io/
PINECONE_API_KEY=your_pinecone_api_key_here
PINECONE_ENVIRONMENT=us-east-1
PINECONE_INDEX_NAME=news-articles
PINECONE_DIMENSION=768

# ============================================
# OpenRouter (Phase 1.4 - Future)
# ============================================
# Get your API key from: https://openrouter.ai/
OPENROUTER_API_KEY=your_openrouter_api_key_here

# ============================================
# News APIs (Phase 2 - Future)
# ============================================
# Get your API key from: https://newsapi.org/
NEWS_API_KEY=your_newsapi_key_here
NEWS_DATA_API_KEY=your_newsdata_key_here
```

### 3. Replace Placeholder Values

**For Phase 1.3 (Pinecone):**

1. **Get Pinecone API Key:**
   - Go to https://www.pinecone.io/
   - Sign up for free account
   - Navigate to "API Keys" in dashboard
   - Copy your API key (starts with `pc-...`)

2. **Update .env file:**
   ```env
   PINECONE_API_KEY=pc-xxxxxxxxxxxxxxxxxxxxxxxxxxxx
   ```

3. **Keep other Pinecone settings as default:**
   ```env
   PINECONE_ENVIRONMENT=us-east-1
   PINECONE_INDEX_NAME=news-articles
   PINECONE_DIMENSION=768
   ```

## File Location

```
news_media-main/
└── backend/
    ├── .env              ← Your API keys go here
    ├── .env.example      ← Template (if exists)
    ├── app/
    ├── database/
    └── ...
```

## Important Notes

### ✅ DO:
- ✅ Create `.env` file in `backend` directory
- ✅ Add your actual API keys
- ✅ Keep `.env` file local (never commit to Git)
- ✅ Use different keys for development/production

### ❌ DON'T:
- ❌ Commit `.env` file to Git (it's in `.gitignore`)
- ❌ Share your API keys publicly
- ❌ Use production keys in development
- ❌ Put API keys directly in code files

## Testing Your Configuration

After setting up your `.env` file, test it:

```powershell
# Test Pinecone connection
cd backend
python test_pinecone_connection.py
```

## Troubleshooting

### "API key not found" error
- Make sure `.env` file exists in `backend` directory
- Check that variable name is correct: `PINECONE_API_KEY` (not `PINECONE_KEY`)
- Verify no extra spaces around the `=` sign
- Make sure you're running from the `backend` directory

### "Failed to initialize" error
- Verify your API key is correct
- Check your internet connection
- Make sure Pinecone account is active
- Try creating a new API key from Pinecone dashboard

## Security Best Practices

1. **Never commit `.env` to version control**
   - Already in `.gitignore`
   - Double-check before committing

2. **Use environment-specific keys**
   - Different keys for dev/staging/prod
   - Rotate keys periodically

3. **Keep keys secret**
   - Don't share in screenshots
   - Don't paste in chat/email
   - Use secret management in production

## Example .env File Structure

```env
# Minimal .env for Phase 1.3 testing
PINECONE_API_KEY=pc-abc123def456ghi789jkl012mno345pqr678stu901vwx234yz
PINECONE_ENVIRONMENT=us-east-1
PINECONE_INDEX_NAME=news-articles
PINECONE_DIMENSION=768
```

That's all you need for Phase 1.3! The other variables can be added later as you progress through phases.

