"""
Migration Script: Add breaking_news_priority column to articles table

This script adds the missing breaking_news_priority column to the articles table.
Run this script if you're getting errors about 'Unknown column breaking_news_priority'.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database.connection import engine
from app.utils.logger import get_logger
from sqlalchemy import text

logger = get_logger("migration")


def add_breaking_news_priority_column():
    """Add breaking_news_priority column to articles table"""
    try:
        logger.info("Starting migration: Add breaking_news_priority column")
        
        with engine.connect() as conn:
            # Check if column already exists
            check_query = text("""
                SELECT COUNT(*) as count
                FROM information_schema.COLUMNS
                WHERE TABLE_SCHEMA = DATABASE()
                AND TABLE_NAME = 'articles'
                AND COLUMN_NAME = 'breaking_news_priority'
            """)
            
            result = conn.execute(check_query)
            exists = result.scalar() > 0
            
            if exists:
                logger.info("Column 'breaking_news_priority' already exists, skipping migration")
                return True
            
            # Add the column
            logger.info("Adding breaking_news_priority column...")
            alter_query = text("""
                ALTER TABLE articles 
                ADD COLUMN breaking_news_priority ENUM('critical', 'high', 'medium') NULL 
                AFTER is_breaking
            """)
            conn.execute(alter_query)
            conn.commit()
            
            # Add index
            logger.info("Adding index for breaking_news_priority...")
            try:
                index_query = text("""
                    CREATE INDEX idx_breaking_priority ON articles(breaking_news_priority)
                """)
                conn.execute(index_query)
                conn.commit()
            except Exception as e:
                # Index might already exist, that's OK
                logger.warning(f"Index creation skipped (might already exist): {e}")
            
            logger.info("✅ Migration completed successfully")
            return True
            
    except Exception as e:
        logger.error(f"❌ Migration failed: {e}")
        return False


if __name__ == "__main__":
    success = add_breaking_news_priority_column()
    sys.exit(0 if success else 1)

