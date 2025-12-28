# Fix Environment Variables

## Issue Found

You added these to your `.env` file:
```env
NEWSDATA_API_KEY=pub_67ef5faf352b4f999d7d01a38c766b9b
```

But the code expects:
```env
NEWS_DATA_API_KEY=pub_67ef5faf352b4f999d7d01a38c766b9b
```

## Fix

Update your `.env` file to use the correct variable name:

```env
# NewsAPI.org (Primary)
NEWS_API_KEY=800c60ba37e9445a9f5e84a710f543a2

# NewsData.io (Fallback) - FIX: Add underscore
NEWS_DATA_API_KEY=pub_67ef5faf352b4f999d7d01a38c766b9b

# Optional: Base URLs
NEWS_API_BASE_URL=https://newsapi.org/v2
NEWS_DATA_BASE_URL=https://newsdata.io/api/1
```

The variable name must be `NEWS_DATA_API_KEY` (with underscore between NEWS and DATA).

