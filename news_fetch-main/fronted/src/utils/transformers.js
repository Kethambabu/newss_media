/**
 * Utility functions for transforming data between backend and frontend formats
 * Backend uses snake_case, frontend may prefer camelCase
 */

/**
 * Convert snake_case object keys to camelCase
 * @param {Object} obj - Object with snake_case keys
 * @returns {Object} Object with camelCase keys
 */
export function snakeToCamel(obj) {
  if (obj === null || obj === undefined || typeof obj !== 'object') {
    return obj
  }
  
  if (Array.isArray(obj)) {
    return obj.map(item => snakeToCamel(item))
  }
  
  const camelObj = {}
  for (const [key, value] of Object.entries(obj)) {
    const camelKey = key.replace(/_([a-z])/g, (_, letter) => letter.toUpperCase())
    camelObj[camelKey] = typeof value === 'object' && value !== null
      ? snakeToCamel(value)
      : value
  }
  return camelObj
}

/**
 * Convert camelCase object keys to snake_case
 * @param {Object} obj - Object with camelCase keys
 * @returns {Object} Object with snake_case keys
 */
export function camelToSnake(obj) {
  if (obj === null || obj === undefined || typeof obj !== 'object') {
    return obj
  }
  
  if (Array.isArray(obj)) {
    return obj.map(item => camelToSnake(item))
  }
  
  const snakeObj = {}
  for (const [key, value] of Object.entries(obj)) {
    const snakeKey = key.replace(/[A-Z]/g, letter => `_${letter.toLowerCase()}`)
    snakeObj[snakeKey] = typeof value === 'object' && value !== null
      ? camelToSnake(value)
      : value
  }
  return snakeObj
}

/**
 * Transform article from backend format (snake_case) to frontend format (camelCase)
 * @param {Object} article - Article object from backend
 * @returns {Object} Article object with camelCase keys
 */
export function transformArticle(article) {
  if (!article) return null
  return snakeToCamel(article)
}

/**
 * Transform verification result from backend format to frontend format
 * @param {Object} result - VerificationResult from backend
 * @returns {Object} VerificationResult with camelCase keys
 */
export function transformVerificationResult(result) {
  if (!result) return null
  return snakeToCamel(result)
}

/**
 * Transform array of articles
 * @param {Array} articles - Array of article objects
 * @returns {Array} Array of transformed articles
 */
export function transformArticles(articles) {
  if (!Array.isArray(articles)) return []
  return articles.map(transformArticle)
}
