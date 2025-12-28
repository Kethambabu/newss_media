# MySQL Configuration - Quick Reference

## Where to Put MySQL Credentials

**File:** `backend/.env`

**Section to Edit:**
```env
# MySQL Database Configuration
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=YOUR_PASSWORD_HERE  ← Replace this!
MYSQL_DATABASE=news_media_db
```

## Step-by-Step

### 1. Open `.env` file
```powershell
cd backend
notepad .env
# Or use your preferred editor
```

### 2. Find MySQL section and update:
```env
MYSQL_PASSWORD=your_actual_mysql_root_password
```

### 3. Save the file

### 4. Test connection:
```powershell
python -c "from app.database.connection import init_db; init_db()"
```

### 5. Initialize database:
```powershell
python database/init_database.py
```

## Example `.env` MySQL Section

```env
# MySQL Database Configuration
MYSQL_HOST=localhost          # Usually localhost
MYSQL_PORT=3306               # Default MySQL port
MYSQL_USER=root               # Usually root
MYSQL_PASSWORD=MyPass123      # YOUR MySQL root password
MYSQL_DATABASE=news_media_db  # Database name (will be created)
MYSQL_POOL_SIZE=10            # Connection pool size
MYSQL_MAX_OVERFLOW=20         # Max overflow connections
```

## Common MySQL Passwords

If you forgot your MySQL password:
- **Windows**: Check MySQL installation notes
- **XAMPP**: Usually empty or "root"
- **WAMP**: Usually empty
- **Linux**: Check during installation

## Reset MySQL Password (if needed)

**Windows:**
```powershell
# Stop MySQL service
net stop MySQL80

# Start MySQL in safe mode
mysqld --skip-grant-tables

# In another terminal, connect and reset:
mysql -u root
ALTER USER 'root'@'localhost' IDENTIFIED BY 'new_password';
FLUSH PRIVILEGES;
```

## Verify MySQL is Running

**Windows:**
```powershell
# Check service status
Get-Service MySQL*

# Or check in Services app
services.msc
```

**Test MySQL connection:**
```powershell
mysql -u root -p
# Enter your password when prompted
```

