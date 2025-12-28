# Phase 1.2: Database Setup - Configuration Guide

## What You Need to Provide

You need to provide your **MySQL credentials** in the `.env` file:

1. **MySQL Host** (usually `localhost`)
2. **MySQL Port** (usually `3306`)
3. **MySQL Username** (usually `root`)
4. **MySQL Password** (your MySQL root password)
5. **Database Name** (we'll use `news_media_db`)

## Where to Provide MySQL Credentials

### Step 1: Edit the `.env` file

Open `backend/.env` file and update these lines:

```env
# MySQL Database Configuration
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password_here
MYSQL_DATABASE=news_media_db
```

**Replace `your_mysql_password_here` with your actual MySQL root password.**

### Step 2: Example `.env` Configuration

```env
# Server Configuration
SERVER_HOST=0.0.0.0
SERVER_PORT=8000
DEBUG=True
ENVIRONMENT=development

# MySQL Database Configuration
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=MySecurePassword123
MYSQL_DATABASE=news_media_db
MYSQL_POOL_SIZE=10
MYSQL_MAX_OVERFLOW=20

# Other settings...
LOG_LEVEL=INFO
```

## MySQL Installation (If Not Installed)

### Windows:
1. Download MySQL Installer from: https://dev.mysql.com/downloads/installer/
2. Run installer and follow setup wizard
3. Remember the root password you set during installation
4. MySQL will be installed as a Windows service

### Linux (Ubuntu/Debian):
```bash
sudo apt update
sudo apt install mysql-server
sudo mysql_secure_installation
```

### Mac:
```bash
brew install mysql
brew services start mysql
mysql_secure_installation
```

## Step-by-Step Setup

### 1. Update `.env` File
Edit `backend/.env` with your MySQL credentials (see above)

### 2. Test MySQL Connection
```powershell
cd backend
python -c "from app.database.connection import init_db; init_db()"
```

### 3. Initialize Database
```powershell
python database/init_database.py
```

This will:
- Create the database if it doesn't exist
- Create all tables
- Insert seed data (categories and sources)

### 4. Verify Setup
```powershell
python -c "from database.init_database import test_connection; test_connection()"
```

## What Gets Created

### Database: `news_media_db`

### Tables Created:
1. **categories** - Article categories (Technology, Politics, etc.)
2. **sources** - News sources with credibility scores
3. **articles** - News articles with analysis results
4. **verifications** - User verification requests
5. **verification_factors** - Detailed verification analysis
6. **verification_sources** - Cross-reference sources
7. **trends** - Trending topics

### Seed Data:
- 11 categories inserted
- 15 common news sources with credibility scores

## Troubleshooting

### Error: "Access denied for user"
- Check MySQL username and password in `.env`
- Verify MySQL is running
- Test connection: `mysql -u root -p`

### Error: "Can't connect to MySQL server"
- Check if MySQL service is running
- Verify host and port in `.env`
- Windows: Check Services → MySQL
- Linux: `sudo systemctl status mysql`

### Error: "Unknown database"
- Run `python database/init_database.py` to create database

## Security Notes

⚠️ **Important:**
- Never commit `.env` file to git (it's in `.gitignore`)
- Use strong MySQL passwords
- For production, create a dedicated database user (not root)
- Restrict database user permissions

## Next Steps After Setup

Once database is initialized:
1. Test the connection works
2. Verify tables are created
3. Check seed data is inserted
4. Proceed to Phase 1.3: Pinecone Setup

