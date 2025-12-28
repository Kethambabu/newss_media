"""
Test MySQL Connection
Helps diagnose connection issues
"""

import sys
from app.config import settings
from app.utils.logger import get_logger

logger = get_logger("mysql_test")

def test_mysql_connection():
    """Test MySQL connection with detailed error messages"""
    print("=" * 60)
    print("MySQL Connection Test")
    print("=" * 60)
    print(f"Host: {settings.mysql_host}")
    print(f"Port: {settings.mysql_port}")
    print(f"User: {settings.mysql_user}")
    print(f"Password: {'*' * len(settings.mysql_password) if settings.mysql_password else '(empty)'}")
    print(f"Database: {settings.mysql_database}")
    print("=" * 60)
    
    # Test 1: Try mysql-connector-python
    print("\n[Test 1] Testing with mysql-connector-python...")
    try:
        import mysql.connector
        connection = mysql.connector.connect(
            host=settings.mysql_host,
            port=settings.mysql_port,
            user=settings.mysql_user,
            password=settings.mysql_password
        )
        print("[OK] Connection successful with mysql-connector-python!")
        cursor = connection.cursor()
        cursor.execute("SELECT VERSION()")
        version = cursor.fetchone()
        print(f"[OK] MySQL Version: {version[0]}")
        cursor.close()
        connection.close()
    except ImportError:
        print("[ERROR] mysql-connector-python not installed")
    except Exception as e:
        print(f"[ERROR] Connection failed: {e}")
        print("\nTroubleshooting:")
        print("1. Is MySQL running? Check: Get-Service | Where-Object {$_.Name -like '*mysql*'}")
        print("2. Is the password correct? Check your .env file")
        print("3. Can you connect manually? Try: mysql -u root -p")
        return False
    
    # Test 2: Try pymysql
    print("\n[Test 2] Testing with pymysql...")
    try:
        import pymysql
        connection = pymysql.connect(
            host=settings.mysql_host,
            port=settings.mysql_port,
            user=settings.mysql_user,
            password=settings.mysql_password
        )
        print("[OK] Connection successful with pymysql!")
        cursor = connection.cursor()
        cursor.execute("SELECT VERSION()")
        version = cursor.fetchone()
        print(f"[OK] MySQL Version: {version[0]}")
        cursor.close()
        connection.close()
    except ImportError:
        print("[ERROR] pymysql not installed")
    except Exception as e:
        print(f"[ERROR] Connection failed: {e}")
        return False
    
    # Test 3: Test SQLAlchemy connection
    print("\n[Test 3] Testing with SQLAlchemy...")
    try:
        from app.database.connection import init_db
        init_db()
        print("[OK] SQLAlchemy connection successful!")
        return True
    except Exception as e:
        print(f"[ERROR] SQLAlchemy connection failed: {e}")
        return False

if __name__ == "__main__":
    success = test_mysql_connection()
    if success:
        print("\n" + "=" * 60)
        print("[OK] All connection tests passed!")
        print("=" * 60)
        sys.exit(0)
    else:
        print("\n" + "=" * 60)
        print("[ERROR] Connection tests failed!")
        print("=" * 60)
        sys.exit(1)

