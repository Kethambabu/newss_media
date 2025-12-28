-- Migration: Add breaking_news_priority column to articles table
-- This column was added to the SQLAlchemy model but was missing from the database schema

ALTER TABLE articles 
ADD COLUMN breaking_news_priority ENUM('critical', 'high', 'medium') NULL 
AFTER is_breaking;

-- Add index for better query performance
CREATE INDEX idx_breaking_priority ON articles(breaking_news_priority);

