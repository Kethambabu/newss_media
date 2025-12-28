-- News & Media Intelligence Platform Database Schema
-- MySQL 8.0+

-- Create database (run this first if database doesn't exist)
-- CREATE DATABASE IF NOT EXISTS news_media_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
-- USE news_media_db;

-- ============================================
-- Reference Tables
-- ============================================

-- Categories table
CREATE TABLE IF NOT EXISTS categories (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    description TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Sources table
CREATE TABLE IF NOT EXISTS sources (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) UNIQUE NOT NULL,
    domain VARCHAR(255),
    credibility_score INT DEFAULT 50 CHECK (credibility_score >= 0 AND credibility_score <= 100),
    description TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_domain (domain),
    INDEX idx_credibility (credibility_score)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- Main Tables
-- ============================================

-- Articles table
CREATE TABLE IF NOT EXISTS articles (
    id VARCHAR(36) PRIMARY KEY,
    title TEXT NOT NULL,
    source VARCHAR(255),
    category VARCHAR(100),
    content TEXT,
    summary TEXT,
    image_url VARCHAR(500),
    article_url VARCHAR(500),
    published_at DATETIME,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    -- Analysis results
    credibility_score INT CHECK (credibility_score >= 0 AND credibility_score <= 100),
    sentiment ENUM('positive', 'neutral', 'negative'),
    is_breaking BOOLEAN DEFAULT FALSE,
    is_trending BOOLEAN DEFAULT FALSE,
    author VARCHAR(255),
    tags TEXT,  -- JSON string of tags
    
    -- Indexes for performance
    INDEX idx_category (category),
    INDEX idx_credibility (credibility_score),
    INDEX idx_published (published_at),
    INDEX idx_breaking (is_breaking),
    INDEX idx_trending (is_trending),
    INDEX idx_source (source),
    INDEX idx_sentiment (sentiment),
    INDEX idx_created (created_at),
    FULLTEXT idx_title_content (title, content)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Verifications table
CREATE TABLE IF NOT EXISTS verifications (
    id VARCHAR(36) PRIMARY KEY,
    input_type ENUM('url', 'text') NOT NULL,
    input_content TEXT,
    score INT CHECK (score >= 0 AND score <= 100),
    verdict ENUM('credible', 'suspicious', 'fake'),
    confidence INT CHECK (confidence >= 0 AND confidence <= 100),
    summary TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_verdict (verdict),
    INDEX idx_created (created_at),
    INDEX idx_score (score)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Verification factors table
CREATE TABLE IF NOT EXISTS verification_factors (
    id VARCHAR(36) PRIMARY KEY,
    verification_id VARCHAR(36) NOT NULL,
    name VARCHAR(255) NOT NULL,
    status ENUM('pass', 'warning', 'fail'),
    detail TEXT,
    FOREIGN KEY (verification_id) REFERENCES verifications(id) ON DELETE CASCADE,
    INDEX idx_verification (verification_id),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Verification sources table
CREATE TABLE IF NOT EXISTS verification_sources (
    id VARCHAR(36) PRIMARY KEY,
    verification_id VARCHAR(36) NOT NULL,
    name VARCHAR(255) NOT NULL,
    url VARCHAR(500),
    match_score INT CHECK (match_score >= 0 AND match_score <= 100),
    FOREIGN KEY (verification_id) REFERENCES verifications(id) ON DELETE CASCADE,
    INDEX idx_verification (verification_id),
    INDEX idx_match (match_score)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Trends table
CREATE TABLE IF NOT EXISTS trends (
    id VARCHAR(36) PRIMARY KEY,
    topic VARCHAR(255) NOT NULL,
    mentions INT DEFAULT 0,
    change_percentage DECIMAL(5,2),
    sentiment ENUM('positive', 'neutral', 'negative'),
    is_hot BOOLEAN DEFAULT FALSE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_topic (topic),
    INDEX idx_mentions (mentions),
    INDEX idx_hot (is_hot),
    INDEX idx_updated (updated_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

