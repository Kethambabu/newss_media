import api from './api.js'

/**
 * Processing service for article processing endpoints
 */

/**
 * Process unprocessed articles
 * @param {Object} [params={}] - Query parameters
 * @param {number} [params.limit=50] - Maximum number of articles to process
 * @param {boolean} [params.force=false] - Force reprocess even if already processed
 * @returns {Promise<Object>} Promise resolving to processing result
 */
export const processUnprocessed = (params = {}) => {
  return api.post('/processing/process-unprocessed', null, { params })
}

/**
 * Process a single article by ID
 * @param {string} articleId - Article ID to process
 * @returns {Promise<Object>} Promise resolving to processing result
 */
export const processArticle = (articleId) => {
  return api.post(`/processing/process-article/${articleId}`)
}

/**
 * Get count of unprocessed articles
 * @returns {Promise<Object>} Promise resolving to unprocessed count
 */
export const getUnprocessedCount = () => {
  return api.get('/processing/unprocessed-count')
}

export const processingService = {
  processUnprocessed,
  processArticle,
  getUnprocessedCount,
}

export default processingService

