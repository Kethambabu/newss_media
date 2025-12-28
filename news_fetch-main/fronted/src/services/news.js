import api from './api.js'

/**
 * News service for interacting with news-related API endpoints
 * Matches backend Phase 3.2 - News Feed Endpoints
 */

/**
 * Get paginated news feed
 * @param {Object} params - Query parameters
 * @param {string} [params.category] - Filter by category (e.g., "Technology", "Politics", "Business")
 * @param {number} [params.limit=20] - Number of articles to return (1-100, default: 20)
 * @param {number} [params.offset=0] - Pagination offset for retrieving next page (default: 0)
 * @param {string} [params.sort="published_at"] - Sort field: "published_at", "created_at", or "credibility_score" (default: published_at)
 * @param {number} [params.credibility_min] - Minimum credibility score filter (0-100)
 * @param {string} [params.sentiment] - Filter by sentiment: "positive", "neutral", or "negative"
 * @returns {Promise<Array>} Promise resolving to array of Article objects
 */
export const getFeed = (params = {}) => {
  return api.get('/news/feed', { params })
}

/**
 * Get single article by ID
 * @param {string} id - Article ID (UUID format)
 * @returns {Promise<Object>} Promise resolving to Article object
 */
export const getArticle = (id) => {
  return api.get(`/news/${id}`)
}

/**
 * Search articles by query (semantic search)
 * @param {string} query - Search query string
 * @param {Object} [params={}] - Additional search parameters
 * @param {number} [params.limit=20] - Number of results to return
 * @param {number} [params.offset=0] - Pagination offset
 * @returns {Promise<Array>} Promise resolving to array of Article objects
 */
export const search = (query, params = {}) => {
  return api.get('/news/search', {
    params: {
      q: query,
      ...params,
    },
  })
}

/**
 * Get breaking news articles
 * @param {Object} [params={}] - Query parameters
 * @param {string} [params.priority] - Filter by priority: "critical", "high", or "medium"
 * @param {number} [params.limit=50] - Number of items to return (1-50, default: 50)
 * @returns {Promise<Object>} Promise resolving to BreakingNewsResponse object
 */
export const getBreakingNews = (params = {}) => {
  return api.get('/news/breaking', { params })
}

/**
 * Get latest breaking news (last 1 hour)
 * @param {Object} [params={}] - Query parameters
 * @param {number} [params.limit=10] - Number of items to return (1-50, default: 10)
 * @returns {Promise<Array>} Promise resolving to array of BreakingNews objects
 */
export const getLatestBreaking = (params = {}) => {
  return api.get('/news/breaking/latest', { params })
}

export const newsService = {
  getFeed,
  getArticle,
  search,
  getBreakingNews,
  getLatestBreaking,
}

export default newsService
