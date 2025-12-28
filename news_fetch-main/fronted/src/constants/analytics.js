/**
 * Analytics-related data structures
 * @fileoverview Data structures for analytics and statistics
 * These match the backend Pydantic schemas exactly
 */

/**
 * Stats card matching backend StatsCard schema
 * @typedef {Object} StatsCard
 * @property {string} label - Stat label (min 1 character, e.g., "Total Articles Analyzed")
 * @property {string} value - Formatted value with commas (e.g., "12,847")
 * @property {string} change - Percentage change (format: "+12.5%" or "-3.1%")
 * @property {"up"|"down"} trend - Trend direction
 */

/**
 * Trending topic matching backend TrendingTopic schema
 * @typedef {Object} TrendingTopic
 * @property {number} id - Unique topic identifier (integer, >= 1)
 * @property {string} name - Topic name (min 1 character)
 * @property {number} mentions - Number of mentions (integer, >= 0)
 * @property {string} change - Change percentage (format: "+234%" or "-12%")
 * @property {"positive"|"neutral"|"negative"} sentiment - Overall topic sentiment
 * @property {boolean} is_hot - Whether topic is hot/trending (default: false)
 * 
 * Note: Backend uses snake_case `is_hot`, not camelCase `isHot`
 */

/**
 * Sentiment topic data matching backend SentimentTopicData schema
 * @typedef {Object} SentimentTopicData
 * @property {string} topic - Topic name (min 1 character)
 * @property {number} positive - Positive sentiment count/percentage (integer, >= 0)
 * @property {number} neutral - Neutral sentiment count/percentage (integer, >= 0)
 * @property {number} negative - Negative sentiment count/percentage (integer, >= 0)
 */

/**
 * Sentiment data matching backend SentimentData schema
 * @typedef {Object} SentimentData
 * @property {number} positive - Positive sentiment percentage (0-100, integer)
 * @property {number} neutral - Neutral sentiment percentage (0-100, integer)
 * @property {number} negative - Negative sentiment percentage (0-100, integer)
 * @property {"up"|"down"} trend - Overall trend direction
 * @property {string} change - Change percentage (format: "+3.2%")
 */

/**
 * Sentiment analysis response matching backend SentimentAnalysisResponse schema
 * @typedef {Object} SentimentAnalysisResponse
 * @property {SentimentData} overall - Overall sentiment statistics
 * @property {SentimentTopicData[]} topics - Sentiment by topic breakdown (default: empty array)
 */

/**
 * Category data matching backend CategoryData schema
 * @typedef {Object} CategoryData
 * @property {string} name - Category name (min 1 character, e.g., "Technology", "Politics")
 * @property {number} value - Percentage value (0-100, integer)
 * @property {string} [color] - Color code (e.g., "hsl(187, 100%, 50%)")
 */

/**
 * Category distribution response matching backend CategoryDistributionResponse schema
 * @typedef {Object} CategoryDistributionResponse
 * @property {CategoryData[]} categories - Category distribution data (min 1 item)
 */

/**
 * Trend data point matching backend TrendDataPoint schema
 * @typedef {Object} TrendDataPoint
 * @property {string} time - Time label (e.g., "00:00", "12:00", "Now")
 * @property {number} credible - Number of credible articles (integer, >= 0)
 * @property {number} fake - Number of fake articles (integer, >= 0)
 * @property {number} neutral - Number of neutral articles (integer, >= 0)
 */

/**
 * Trend chart response matching backend TrendChartResponse schema
 * @typedef {Object} TrendChartResponse
 * @property {TrendDataPoint[]} data - Trend chart data points (min 1 item)
 */

/**
 * Trending topics response matching backend TrendingTopicsResponse schema
 * @typedef {Object} TrendingTopicsResponse
 * @property {TrendingTopic[]} topics - List of trending topics (min 1 item)
 */

/**
 * Stats cards response matching backend StatsCardsResponse schema
 * @typedef {Object} StatsCardsResponse
 * @property {StatsCard[]} stats - Array of statistics cards (min 1, max 10 items)
 */

/**
 * Trend directions
 * @type {Object}
 */
export const TREND_DIRECTIONS = {
  UP: 'up',
  DOWN: 'down',
}

/**
 * Sentiment types (same as news constants)
 * @type {Object}
 */
export const SENTIMENT_TYPES = {
  POSITIVE: 'positive',
  NEUTRAL: 'neutral',
  NEGATIVE: 'negative',
}
