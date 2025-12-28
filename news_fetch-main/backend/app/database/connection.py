"""
MySQL Database Connection Management
Handles database connection pooling and session management
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool
from contextlib import contextmanager
from typing import Generator
from app.config import settings
from app.utils.logger import get_logger

logger = get_logger("database")

# Create database engine with connection pooling
engine = create_engine(
    settings.mysql_url,
    poolclass=QueuePool,
    pool_size=settings.mysql_pool_size,
    max_overflow=settings.mysql_max_overflow,
    pool_pre_ping=True,  # Verify connections before using
    echo=settings.debug,  # Log SQL queries in debug mode
)

# Create session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


def init_db():
    """Initialize database connection and create tables"""
    try:
        logger.info("Initializing database connection...")
        logger.info(f"Database: {settings.mysql_database} at {settings.mysql_host}:{settings.mysql_port}")
        
        # Test connection
        with engine.connect() as conn:
            from sqlalchemy import text
            conn.execute(text("SELECT 1"))
        
        logger.info("Database connection established successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        logger.error("Make sure:")
        logger.error("1. MySQL is running")
        logger.error("2. Database credentials in .env are correct")
        logger.error("3. Database exists (run: python database/init_database.py)")
        raise


def close_db():
    """Close database connections"""
    try:
        engine.dispose()
        logger.info("Database connections closed")
    except Exception as e:
        logger.error(f"Error closing database connections: {e}")


@contextmanager
def get_db() -> Generator[Session, None, None]:
    """
    Get database session context manager
    
    Yields:
        Database session
    """
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception as e:
        session.rollback()
        logger.error(f"Database session error: {e}")
        raise
    finally:
        session.close()


def get_db_session():
    """
    Get database session (for FastAPI dependency injection)
    
    Yields:
        Database session
    """
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        db.rollback()
        logger.error(f"Database session error in dependency: {e}")
        raise
    finally:
        db.close()

