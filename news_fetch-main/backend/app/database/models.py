"""
SQLAlchemy Database Models
Defines all database tables and relationships
"""

from sqlalchemy import (
    Column, String, Integer, Float, Boolean, DateTime, Text, 
    Enum, ForeignKey, Index
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

Base = declarative_base()


class SentimentEnum(str, enum.Enum):
    """Sentiment enumeration"""
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"


class VerdictEnum(str, enum.Enum):
    """Verification verdict enumeration"""
    CREDIBLE = "credible"
    SUSPICIOUS = "suspicious"
    FAKE = "fake"


class StatusEnum(str, enum.Enum):
    """Factor status enumeration"""
    PASS = "pass"
    WARNING = "warning"
    FAIL = "fail"


class BreakingNewsPriorityEnum(str, enum.Enum):
    """Breaking news priority enumeration"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"


class Article(Base):
    """News articles table"""
    __tablename__ = "articles"
    
    id = Column(String(36), primary_key=True)
    title = Column(Text, nullable=False)
    source = Column(String(255))
    category = Column(String(100))
    content = Column(Text)
    summary = Column(Text)
    image_url = Column(String(500))
    article_url = Column(String(500))
    published_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Analysis results
    credibility_score = Column(Integer)
    sentiment = Column(Enum(SentimentEnum))
    is_breaking = Column(Boolean, default=False)
    breaking_news_priority = Column(Enum(BreakingNewsPriorityEnum))
    is_trending = Column(Boolean, default=False)
    author = Column(String(255))
    tags = Column(Text)  # JSON string of tags
    
    # Indexes
    __table_args__ = (
        Index("idx_category", "category"),
        Index("idx_credibility", "credibility_score"),
        Index("idx_published", "published_at"),
        Index("idx_breaking", "is_breaking"),
        Index("idx_trending", "is_trending"),
        Index("idx_source", "source"),
    )


class Verification(Base):
    """Verification requests table"""
    __tablename__ = "verifications"
    
    id = Column(String(36), primary_key=True)
    input_type = Column(Enum("url", "text", name="input_type_enum"))
    input_content = Column(Text)
    score = Column(Integer)
    verdict = Column(Enum(VerdictEnum))
    confidence = Column(Integer)
    summary = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    factors = relationship("VerificationFactor", back_populates="verification", cascade="all, delete-orphan")
    sources = relationship("VerificationSource", back_populates="verification", cascade="all, delete-orphan")
    
    # Indexes
    __table_args__ = (
        Index("idx_verdict", "verdict"),
        Index("idx_created", "created_at"),
    )


class VerificationFactor(Base):
    """Verification analysis factors table"""
    __tablename__ = "verification_factors"
    
    id = Column(String(36), primary_key=True)
    verification_id = Column(String(36), ForeignKey("verifications.id"), nullable=False)
    name = Column(String(255), nullable=False)
    status = Column(Enum(StatusEnum))
    detail = Column(Text)
    
    # Relationships
    verification = relationship("Verification", back_populates="factors")


class VerificationSource(Base):
    """Cross-reference sources table"""
    __tablename__ = "verification_sources"
    
    id = Column(String(36), primary_key=True)
    verification_id = Column(String(36), ForeignKey("verifications.id"), nullable=False)
    name = Column(String(255), nullable=False)
    url = Column(String(500))
    match_score = Column(Integer)
    
    # Relationships
    verification = relationship("Verification", back_populates="sources")


class Trend(Base):
    """Trending topics table"""
    __tablename__ = "trends"
    
    id = Column(String(36), primary_key=True)
    topic = Column(String(255), nullable=False)
    mentions = Column(Integer, default=0)
    change_percentage = Column(Float)
    sentiment = Column(Enum(SentimentEnum))
    is_hot = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Indexes
    __table_args__ = (
        Index("idx_topic", "topic"),
        Index("idx_mentions", "mentions"),
        Index("idx_hot", "is_hot"),
    )


class Category(Base):
    """Category reference table"""
    __tablename__ = "categories"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)


class Source(Base):
    """News source reference table"""
    __tablename__ = "sources"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), unique=True, nullable=False)
    domain = Column(String(255))
    credibility_score = Column(Integer, default=50)
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Indexes
    __table_args__ = (
        Index("idx_domain", "domain"),
        Index("idx_credibility", "credibility_score"),
    )

