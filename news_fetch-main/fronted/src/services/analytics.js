import api from './api.js'

/**
 * Analytics service for interacting with analytics-related API endpoints
 * Matches backend Phase 3.5 - Analytics Endpoints
 */

/**
 * Get dashboard statistics
 * @returns {Promise<Array>} Promise resolving to array of StatsCard objects
 */
export const getStats = () => {
  return api.get('/analytics/stats')
}

/**
 * Get trending topics
 * @returns {Promise<Object>} Promise resolving to TrendingTopicsResponse object
 */
export const getTrends = () => {
  return api.get('/analytics/trends')
}

/**
 * Get sentiment analysis
 * @returns {Promise<Object>} Promise resolving to SentimentAnalysisResponse object
 */
export const getSentiment = () => {
  return api.get('/analytics/sentiment')
}

/**
 * Get category distribution
 * @returns {Promise<Object>} Promise resolving to CategoryDistributionResponse object
 */
export const getCategories = () => {
  return api.get('/analytics/categories')
}

/**
 * Get trend chart data
 * @returns {Promise<Object>} Promise resolving to TrendChartResponse object
 */
export const getTrendChart = () => {
  return api.get('/analytics/trend-chart')
}

export const analyticsService = {
  getStats,
  getTrends,
  getSentiment,
  getCategories,
  getTrendChart,
}

export default analyticsService

