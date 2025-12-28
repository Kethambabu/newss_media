# MySQL Workbench - Refresh Tables Issue

## Problem
Tables exist in the database but don't show in MySQL Workbench.

## Solution: Refresh MySQL Workbench

### Method 1: Refresh Schema (Easiest)
1. In MySQL Workbench, look at the left panel (Navigator)
2. Right-click on `news_media_db` schema
3. Click **"Refresh All"** or **"Refresh"**
4. Tables should appear

### Method 2: Reconnect
1. Close the current connection tab
2. Double-click your connection again
3. Tables should load

### Method 3: Manual Query
Run this SQL query in MySQL Workbench:

```sql
USE news_media_db;
SHOW TABLES;
```

You should see:
```
+---------------------------+
| Tables_in_news_media_db   |
+---------------------------+
| articles                  |
| categories                |
| sources                   |
| trends                    |
| verification_factors       |
| verification_sources       |
| verifications             |
+---------------------------+
7 rows in set
```

### Method 4: Verify with Python Script
Run this command in PowerShell:

```powershell
cd backend
python verify_tables.py
```

This will show all tables and their structure.

## Expected Tables

You should see these 7 tables:

1. **articles** - News articles with analysis
2. **categories** - Article categories (11 rows)
3. **sources** - News sources (15 rows)
4. **trends** - Trending topics
5. **verification_factors** - Verification analysis factors
6. **verification_sources** - Cross-reference sources
7. **verifications** - User verification requests

## Quick SQL Queries to Test

### View Categories:
```sql
SELECT * FROM categories;
```

### View Sources:
```sql
SELECT * FROM sources;
```

### View Table Structure:
```sql
DESCRIBE articles;
```

## If Tables Still Don't Show

1. **Check you're in the right database:**
   ```sql
   SELECT DATABASE();
   ```
   Should return: `news_media_db`

2. **Verify tables exist:**
   ```sql
   SHOW TABLES;
   ```

3. **If tables are missing, re-run initialization:**
   ```powershell
   python database/init_database.py
   ```

