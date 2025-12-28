# Phase 1.3: Pinecone Vector Database Setup - Guide

## Overview

This guide will help you set up Pinecone vector database for Phase 1.3.

## Step 1: Get Pinecone API Key

1. **Create Pinecone Account**
   - Go to: https://www.pinecone.io/
   - Sign up for a free account
   - Free tier includes 1 index with 100K vectors

2. **Get Your API Key**
   - After signing up, go to your dashboard
   - Navigate to "API Keys" section
   - Copy your API key (starts with something like `pc-...`)

## Step 2: Configure Environment Variables

### Option A: Create .env file manually

Create a `.env` file in the `backend` directory with the following content:

```env
# Pinecone Configuration
PINECONE_API_KEY=your_pinecone_api_key_here
PINECONE_ENVIRONMENT=us-east-1
PINECONE_INDEX_NAME=news-articles
PINECONE_DIMENSION=768
```

**Important:** Replace `your_pinecone_api_key_here` with your actual API key from Step 1.

### Option B: Add to existing .env file

If you already have a `.env` file (from Phase 1.2), just add these lines:

```env
PINECONE_API_KEY=your_pinecone_api_key_here
PINECONE_ENVIRONMENT=us-east-1
PINECONE_INDEX_NAME=news-articles
PINECONE_DIMENSION=768
```

## Step 3: Test Pinecone Connection

Run the test script to verify everything is working:

```powershell
cd backend
python test_pinecone_connection.py
```

**Expected Output:**
```
============================================================
Pinecone Connection Test
============================================================

✅ API Key found: pc-xxxxx...
✅ Index name: news-articles
✅ Dimension: 768
✅ Environment: us-east-1

Initializing Pinecone service...
✅ Pinecone initialized successfully

Getting index statistics...
✅ Total vectors: 0
✅ Dimension: 768
ℹ️  No namespaces yet (this is normal for a new index)

Testing basic operations...
  - Testing upsert operation...
    ✅ Upsert successful
  - Testing search operation...
    ✅ Search successful - found 1 result(s)
  - Testing duplicate detection...
    ✅ Duplicate detection working
  - Cleaning up test data...
    ✅ Test data deleted

============================================================
✅ All tests passed! Pinecone is ready to use.
============================================================
```

## Step 4: Verify in Application

Start the FastAPI application:

```powershell
python -m app.main
```

You should see in the logs:
```
INFO:news_media: Initializing Pinecone vector database...
INFO:pinecone: Initializing Pinecone connection...
INFO:pinecone: Index 'news-articles' already exists
INFO:pinecone: Pinecone initialized successfully
INFO:news_media: ✅ Pinecone initialized successfully
```

## Troubleshooting

### Error: "PINECONE_API_KEY not found"
- Make sure you created a `.env` file in the `backend` directory
- Check that the API key is spelled correctly: `PINECONE_API_KEY` (not `PINECONE_KEY`)
- Verify the `.env` file is in the correct location: `backend/.env`

### Error: "Failed to initialize Pinecone"
- Verify your API key is correct
- Check your internet connection
- Make sure you have a Pinecone account and the API key is active
- Try creating a new API key from Pinecone dashboard

### Error: "Index creation failed"
- Check that you haven't exceeded your free tier limits
- Verify the index name doesn't conflict with existing indexes
- Try a different index name in `.env`: `PINECONE_INDEX_NAME=news-articles-dev`

## What's Next?

Once Pinecone is set up and tested:

1. ✅ **Phase 1.3 Complete** - Pinecone is ready
2. **Proceed to Phase 1.4** - OpenRouter Integration Setup
   - This will enable embedding generation
   - Then you can start storing real article embeddings

## Pinecone Configuration Details

- **Dimension**: 768 (for Gemini embeddings)
- **Metric**: Cosine similarity (best for text embeddings)
- **Index Type**: Serverless (recommended, no infrastructure management)
- **Namespaces**:
  - `articles` - For article embeddings
  - `verifications` - For verification query embeddings

## API Key Security

⚠️ **Important Security Notes:**

1. **Never commit `.env` file to Git**
   - The `.env` file is already in `.gitignore`
   - Never share your API key publicly

2. **Keep your API key secret**
   - Don't share it in screenshots or documentation
   - Rotate it if accidentally exposed

3. **Use different keys for development/production**
   - Create separate Pinecone projects for dev/prod
   - Use different `.env` files for each environment

## Support

If you encounter issues:
1. Check Pinecone documentation: https://docs.pinecone.io/
2. Check application logs: `backend/logs/app.log`
3. Run test script: `python test_pinecone_connection.py`

