import api, { createApiWithTimeout, getErrorMessage } from './api.js'

/**
 * Verification service for interacting with verification-related API endpoints
 * Matches backend Phase 3.3 - Verification Endpoints
 */

/**
 * Verify news article from URL or text
 * Uses extended timeout (90 seconds) for verification process
 * @param {Object} request - Verification request
 * @param {"url"|"text"} request.type - Input type: "url" or "text"
 * @param {string} request.content - URL string or text content to verify
 * @returns {Promise<Object>} Promise resolving to VerificationResult object
 */
export const verifyNews = async (request) => {
  // Use extended timeout for verification (90 seconds)
  const verificationApi = createApiWithTimeout(90000)
  
  try {
    // The interceptor will return response.data directly
    const result = await verificationApi.post('/news/verify', request)
    
    // Validate response structure
    if (!result || typeof result !== 'object') {
      throw new Error('Invalid response format from server')
    }
    
    // Log for debugging
    console.log('Verification API response:', result)
    
    return result
  } catch (error) {
    // Re-throw with formatted error message
    const errorMessage = getErrorMessage(error, 'Verification failed')
    console.error('Verification API error:', error)
    throw {
      ...error,
      message: errorMessage,
    }
  }
}

/**
 * Get verification result by ID
 * @param {string} verificationId - Verification ID (UUID format)
 * @returns {Promise<Object>} Promise resolving to VerificationResult object
 */
export const getVerification = (verificationId) => {
  return api.get(`/news/verify/${verificationId}`)
}

/**
 * Alias for verifyNews to match plan interface
 * @param {Object} request - Verification request
 * @returns {Promise<Object>} Promise resolving to VerificationResult object
 */
export const verify = verifyNews

export const verificationService = {
  verify, // Alias to match plan interface
  verifyNews, // More descriptive name
  getVerification,
}

export default verificationService

