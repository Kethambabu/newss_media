"""
Logging Configuration
Sets up structured logging for the application
"""

import logging
import sys
import os
from pathlib import Path
from app.config import settings

# Try to import jsonlogger, fallback to standard if not available
try:
    from pythonjsonlogger import jsonlogger
    HAS_JSON_LOGGER = True
except ImportError:
    HAS_JSON_LOGGER = False


class UTF8StreamHandler(logging.StreamHandler):
    """
    Custom StreamHandler that handles Unicode characters gracefully
    by replacing problematic characters instead of raising errors
    """
    def emit(self, record):
        try:
            msg = self.format(record)
            stream = self.stream
            # Try to write with UTF-8 encoding
            try:
                stream.write(msg + self.terminator)
                self.flush()
            except UnicodeEncodeError:
                # If encoding fails, replace problematic characters
                safe_msg = msg.encode('ascii', errors='replace').decode('ascii')
                stream.write(safe_msg + self.terminator)
                self.flush()
        except Exception:
            self.handleError(record)


def setup_logger(name: str = "news_media") -> logging.Logger:
    """
    Set up and configure application logger
    
    Args:
        name: Logger name
        
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, settings.log_level.upper()))
    
    # Remove existing handlers
    logger.handlers.clear()
    
    # Create logs directory if it doesn't exist
    log_file_path = Path(settings.log_file)
    log_file_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Console handler with UTF-8 support
    # Try to set stdout encoding to UTF-8 if possible
    try:
        if hasattr(sys.stdout, 'reconfigure'):
            sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except (AttributeError, ValueError):
        pass
    
    console_handler = UTF8StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    
    if settings.log_format == "json" and HAS_JSON_LOGGER:
        # JSON formatter for structured logging
        formatter = jsonlogger.JsonFormatter(
            "%(asctime)s %(name)s %(levelname)s %(message)s %(pathname)s %(lineno)d"
        )
    else:
        # Standard formatter
        formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
    
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File handler with UTF-8 encoding
    file_handler = logging.FileHandler(settings.log_file, encoding='utf-8', errors='replace')
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    # Prevent propagation to root logger
    logger.propagate = False
    
    return logger


def get_logger(name: str = "news_media") -> logging.Logger:
    """
    Get or create logger instance
    
    Args:
        name: Logger name
        
    Returns:
        Logger instance
    """
    logger = logging.getLogger(name)
    if not logger.handlers:
        return setup_logger(name)
    return logger

