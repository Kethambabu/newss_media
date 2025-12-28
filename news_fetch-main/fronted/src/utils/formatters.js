/**
 * Utility functions for formatting data
 */

/**
 * Format number with commas
 * @param {number} num - Number to format
 * @returns {string} Formatted number string
 */
export function formatNumber(num) {
  if (num === null || num === undefined) return '0'
  return num.toLocaleString('en-US')
}

/**
 * Format percentage
 * @param {number} num - Number to format as percentage
 * @param {number} decimals - Number of decimal places (default: 1)
 * @returns {string} Formatted percentage string
 */
export function formatPercentage(num, decimals = 1) {
  if (num === null || num === undefined) return '0%'
  return `${num.toFixed(decimals)}%`
}

/**
 * Format relative time (e.g., "2 min ago")
 * @param {string|Date} date - Date string or Date object
 * @returns {string} Relative time string
 */
export function formatRelativeTime(date) {
  if (!date) return 'Unknown'
  
  const now = new Date()
  const then = new Date(date)
  const diffInSeconds = Math.floor((now - then) / 1000)
  
  if (diffInSeconds < 60) {
    return `${diffInSeconds} sec ago`
  }
  
  const diffInMinutes = Math.floor(diffInSeconds / 60)
  if (diffInMinutes < 60) {
    return `${diffInMinutes} min ago`
  }
  
  const diffInHours = Math.floor(diffInMinutes / 60)
  if (diffInHours < 24) {
    return `${diffInHours} hour${diffInHours > 1 ? 's' : ''} ago`
  }
  
  const diffInDays = Math.floor(diffInHours / 24)
  if (diffInDays < 7) {
    return `${diffInDays} day${diffInDays > 1 ? 's' : ''} ago`
  }
  
  const diffInWeeks = Math.floor(diffInDays / 7)
  return `${diffInWeeks} week${diffInWeeks > 1 ? 's' : ''} ago`
}

/**
 * Format credibility score with color class
 * @param {number} score - Credibility score (0-100)
 * @returns {Object} Object with score and color class
 */
export function formatCredibilityScore(score) {
  if (score >= 70) {
    return { score, color: 'high', label: 'High' }
  } else if (score >= 40) {
    return { score, color: 'medium', label: 'Medium' }
  } else {
    return { score, color: 'low', label: 'Low' }
  }
}
