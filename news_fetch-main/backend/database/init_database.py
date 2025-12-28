"""
Database Initialization Script
Creates database, tables, and seed data
"""

import mysql.connector
from mysql.connector import Error
from pathlib import Path
import sys
import os

# Add parent directory to path to import app modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.config import settings
from app.utils.logger import get_logger

logger = get_logger("database_init")


def read_sql_file(file_path: str) -> str:
    """Read SQL file content"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        logger.error(f"SQL file not found: {file_path}")
        return None


def execute_sql_file(cursor, file_path: str):
    """Execute SQL file"""
    sql_content = read_sql_file(file_path)
    if not sql_content:
        return False
    
    try:
        # Remove comments and split by semicolon
        lines = []
        for line in sql_content.split('\n'):
            # Remove inline comments
            if '--' in line:
                line = line[:line.index('--')]
            lines.append(line)
        
        # Join lines and split by semicolon
        content = '\n'.join(lines)
        statements = [s.strip() for s in content.split(';') if s.strip()]
        
        for statement in statements:
            if statement and not statement.startswith('--'):
                try:
                    cursor.execute(statement)
                except Error as e:
                    # Some errors are OK (like table already exists)
                    if "already exists" not in str(e).lower() and "duplicate" not in str(e).lower():
                        logger.warning(f"Statement warning: {e}")
                        logger.debug(f"Statement: {statement[:100]}...")
        
        logger.info(f"Successfully executed: {file_path}")
        return True
    except Error as e:
        logger.error(f"Error executing {file_path}: {e}")
        return False


def create_database_if_not_exists():
    """Create database if it doesn't exist"""
    try:
        # Connect without specifying database
        connection = mysql.connector.connect(
            host=settings.mysql_host,
            port=settings.mysql_port,
            user=settings.mysql_user,
            password=settings.mysql_password
        )
        
        cursor = connection.cursor()
        
        # Create database
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {settings.mysql_database} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        logger.info(f"Database '{settings.mysql_database}' created or already exists")
        
        cursor.close()
        connection.close()
        return True
        
    except Error as e:
        logger.error(f"Error creating database: {e}")
        return False


def initialize_database():
    """Initialize database with schema and seed data"""
    try:
        # Create database first
        if not create_database_if_not_exists():
            return False
        
        # Connect to the database
        connection = mysql.connector.connect(
            host=settings.mysql_host,
            port=settings.mysql_port,
            user=settings.mysql_user,
            password=settings.mysql_password,
            database=settings.mysql_database
        )
        
        cursor = connection.cursor()
        
        # Get database directory
        db_dir = Path(__file__).parent
        
        # Execute schema file
        schema_file = db_dir / "schema.sql"
        if schema_file.exists():
            logger.info("Creating database schema...")
            if not execute_sql_file(cursor, str(schema_file)):
                cursor.close()
                connection.close()
                return False
        else:
            logger.warning(f"Schema file not found: {schema_file}")
        
        # Commit schema changes
        connection.commit()
        
        # Execute seed data file
        seed_file = db_dir / "seed_data.sql"
        if seed_file.exists():
            logger.info("Inserting seed data...")
            if not execute_sql_file(cursor, str(seed_file)):
                cursor.close()
                connection.close()
                return False
            connection.commit()
        else:
            logger.warning(f"Seed file not found: {seed_file}")
        
        cursor.close()
        connection.close()
        
        logger.info("Database initialization completed successfully!")
        return True
        
    except Error as e:
        logger.error(f"Error initializing database: {e}")
        return False


def test_connection():
    """Test database connection"""
    try:
        connection = mysql.connector.connect(
            host=settings.mysql_host,
            port=settings.mysql_port,
            user=settings.mysql_user,
            password=settings.mysql_password,
            database=settings.mysql_database
        )
        
        cursor = connection.cursor()
        cursor.execute("SELECT VERSION()")
        version = cursor.fetchone()
        logger.info(f"MySQL version: {version[0]}")
        
        cursor.execute("SELECT COUNT(*) FROM categories")
        category_count = cursor.fetchone()[0]
        logger.info(f"Categories in database: {category_count}")
        
        cursor.execute("SELECT COUNT(*) FROM sources")
        source_count = cursor.fetchone()[0]
        logger.info(f"Sources in database: {source_count}")
        
        cursor.close()
        connection.close()
        
        logger.info("Database connection test successful!")
        return True
        
    except Error as e:
        logger.error(f"Database connection test failed: {e}")
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("Database Initialization")
    print("=" * 60)
    print(f"Host: {settings.mysql_host}:{settings.mysql_port}")
    print(f"Database: {settings.mysql_database}")
    print(f"User: {settings.mysql_user}")
    print("=" * 60)
    
    if initialize_database():
        print("\n[OK] Database initialized successfully!")
        print("\nTesting connection...")
        if test_connection():
            print("[OK] Connection test passed!")
            sys.exit(0)
        else:
            print("[ERROR] Connection test failed!")
            sys.exit(1)
    else:
        print("\n[ERROR] Database initialization failed!")
        sys.exit(1)

