"""
Helper utility functions
"""

import uuid
from datetime import datetime, timezone
from typing import Optional
from dateutil import parser


def generate_uuid() -> str:
    """
    Generate a unique UUID string
    
    Returns:
        UUID string
    """
    return str(uuid.uuid4())


def format_timestamp(timestamp: datetime, format: str = "%Y-%m-%d %H:%M:%S") -> str:
    """
    Format datetime to string
    
    Args:
        timestamp: Datetime object
        format: Format string
        
    Returns:
        Formatted timestamp string
    """
    if timestamp is None:
        return ""
    return timestamp.strftime(format)


def calculate_time_ago(timestamp: datetime) -> str:
    """
    Calculate human-readable time ago string
    
    Args:
        timestamp: Datetime object
        
    Returns:
        Time ago string (e.g., "2 min ago", "1 hour ago")
    """
    if timestamp is None:
        return "Unknown"
    
    # Ensure timestamp is timezone-aware
    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)
    
    now = datetime.now(timezone.utc)
    diff = now - timestamp
    
    seconds = int(diff.total_seconds())
    minutes = seconds // 60
    hours = minutes // 60
    days = hours // 24
    
    if days > 0:
        return f"{days} day{'s' if days > 1 else ''} ago"
    elif hours > 0:
        return f"{hours} hour{'s' if hours > 1 else ''} ago"
    elif minutes > 0:
        return f"{minutes} min ago"
    else:
        return "Just now"


def parse_datetime(date_string: Optional[str]) -> Optional[datetime]:
    """
    Parse datetime string to datetime object
    
    Args:
        date_string: Date string in various formats
        
    Returns:
        Datetime object or None
    """
    if not date_string:
        return None
    
    try:
        return parser.parse(date_string)
    except (ValueError, TypeError):
        return None


def truncate_text(text: str, max_length: int = 200) -> str:
    """
    Truncate text to maximum length
    
    Args:
        text: Text to truncate
        max_length: Maximum length
        
    Returns:
        Truncated text with ellipsis if needed
    """
    if not text:
        return ""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."

