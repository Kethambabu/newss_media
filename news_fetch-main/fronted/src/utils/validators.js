/**
 * Utility functions for validation
 */

/**
 * Validate URL format
 * @param {string} url - URL string to validate
 * @returns {boolean} True if valid URL
 */
export function isValidUrl(url) {
  if (!url || typeof url !== 'string') return false
  
  try {
    const urlObj = new URL(url)
    return urlObj.protocol === 'http:' || urlObj.protocol === 'https:'
  } catch {
    return false
  }
}

/**
 * Validate email format
 * @param {string} email - Email string to validate
 * @returns {boolean} True if valid email
 */
export function isValidEmail(email) {
  if (!email || typeof email !== 'string') return false
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  return emailRegex.test(email)
}

/**
 * Validate article ID format
 * @param {string} id - Article ID to validate
 * @returns {boolean} True if valid ID
 */
export function isValidArticleId(id) {
  if (!id || typeof id !== 'string') return false
  // UUID format or alphanumeric
  return /^[a-zA-Z0-9-]+$/.test(id) && id.length > 0
}

/**
 * Validate verification input
 * @param {Object} input - Verification input object
 * @param {string} input.type - Input type ("url" or "text")
 * @param {string} input.content - Input content
 * @returns {Object} Validation result with isValid and error message
 */
export function validateVerificationInput(input) {
  if (!input || typeof input !== 'object') {
    return { isValid: false, error: 'Invalid input format' }
  }
  
  if (!input.type || (input.type !== 'url' && input.type !== 'text')) {
    return { isValid: false, error: 'Type must be "url" or "text"' }
  }
  
  if (!input.content || typeof input.content !== 'string' || input.content.trim().length === 0) {
    return { isValid: false, error: 'Content is required' }
  }
  
  if (input.type === 'url' && !isValidUrl(input.content)) {
    return { isValid: false, error: 'Invalid URL format' }
  }
  
  if (input.type === 'text' && input.content.trim().length < 10) {
    return { isValid: false, error: 'Text must be at least 10 characters' }
  }
  
  return { isValid: true, error: null }
}
