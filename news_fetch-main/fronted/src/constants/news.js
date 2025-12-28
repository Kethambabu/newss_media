/**
 * News-related data structures
 * @fileoverview Data structures for news articles and breaking news
 * These match the backend Pydantic schemas exactly (snake_case field names)
 */

/**
 * Article data structure matching backend Article schema
 * @typedef {Object} Article
 * @property {string} id - Unique article identifier (UUID format)
 * @property {string} title - Article title (1-500 characters)
 * @property {string} source - News source name (1-255 characters)
 * @property {string} category - Article category (1-100 characters)
 * @property {string} summary - Article summary (min 1 character)
 * @property {string} [image_url] - Article image URL (max 500 characters, must start with http:// or https://)
 * @property {string} [article_url] - Original article URL (max 500 characters, must start with http:// or https://)
 * @property {string} timestamp - Relative time string (e.g., "2 min ago", "1 hour ago")
 * @property {number} credibility_score - Credibility score (0-100, integer)
 * @property {"positive"|"neutral"|"negative"} sentiment - Article sentiment
 * @property {boolean} [is_breaking] - Whether article is breaking news (default: false)
 * @property {boolean} [is_trending] - Whether article is trending (default: false)
 */

/**
 * Breaking news data structure matching backend BreakingNews schema
 * @typedef {Object} BreakingNews
 * @property {number} id - Unique breaking news identifier (integer, >= 1)
 * @property {string} title - Breaking news title (1-500 characters)
 * @property {"critical"|"high"|"medium"} priority - Priority level
 * @property {string} time - Relative time string (e.g., "2 min ago", "15 min ago")
 * @property {string} source - News source (1-255 characters)
 * @property {number} credibility - Credibility score (0-100, integer)
 */

/**
 * News categories
 * @type {string[]}
 */
export const NEWS_CATEGORIES = [
  'Technology',
  'Business',
  'Politics',
  'Health',
  'Science',
  'Sports',
  'Entertainment',
  'World',
  'Other',
]

/**
 * Sentiment types
 * @type {Object}
 */
export const SENTIMENT_TYPES = {
  POSITIVE: 'positive',
  NEUTRAL: 'neutral',
  NEGATIVE: 'negative',
}

/**
 * Breaking news priority levels
 * @type {Object}
 */
export const BREAKING_NEWS_PRIORITY = {
  CRITICAL: 'critical',
  HIGH: 'high',
  MEDIUM: 'medium',
}
