import axios from 'axios'

// Get base URL from environment variables
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'
const API_VERSION = '/api/v1'

// Create axios instance with default configuration
const api = axios.create({
  baseURL: `${API_BASE_URL}${API_VERSION}`,
  timeout: 30000, // 30 seconds default timeout
  headers: {
    'Content-Type': 'application/json',
    'Accept': 'application/json',
  },
})

// Request interceptor
api.interceptors.request.use(
  (config) => {
    // Add any auth tokens or headers here if needed
    // const token = localStorage.getItem('token')
    // if (token) {
    //   config.headers.Authorization = `Bearer ${token}`
    // }
    
    // Log request in development
    if (import.meta.env.DEV) {
      console.log(`[API Request] ${config.method?.toUpperCase()} ${config.url}`, config.params || config.data || '')
    }
    
    return config
  },
  (error) => {
    console.error('[API Request Error]', error)
    return Promise.reject(error)
  }
)

// Response interceptor
api.interceptors.response.use(
  (response) => {
    // Log response in development
    if (import.meta.env.DEV) {
      console.log(`[API Response] ${response.config.method?.toUpperCase()} ${response.config.url}`, response.data)
    }
    
    // Return data directly (FastAPI returns data in response.data)
    return response.data
  },
  (error) => {
    // Handle errors based on backend error format
    if (error.response) {
      // Server responded with error status
      const { status, data } = error.response
      
      // Backend uses {detail: "error message"} format for errors
      const errorMessage = data?.detail || data?.message || error.message || 'An error occurred'
      
      // Create error object matching backend response structure
      const apiError = {
        status,
        message: errorMessage,
        detail: data?.detail,
        data: data,
        url: error.config?.url,
        method: error.config?.method,
      }
      
      // Handle specific status codes based on backend implementation
      switch (status) {
        case 400:
          // Bad Request - Invalid query parameters or request body
          console.error('[API Error 400] Bad Request:', errorMessage)
          break
        case 401:
          // Unauthorized - Authentication required
          console.error('[API Error 401] Unauthorized:', errorMessage)
          // Could trigger auth flow here
          break
        case 403:
          // Forbidden - Access denied
          console.error('[API Error 403] Forbidden:', errorMessage)
          break
        case 404:
          // Not Found - Resource doesn't exist
          console.error('[API Error 404] Not Found:', errorMessage)
          break
        case 500:
          // Internal Server Error
          console.error('[API Error 500] Server Error:', errorMessage)
          break
        case 503:
          // Service Unavailable - Database connection error
          console.error('[API Error 503] Service Unavailable:', errorMessage)
          break
        case 504:
          // Gateway Timeout - Verification process exceeded timeout
          console.error('[API Error 504] Gateway Timeout:', errorMessage)
          break
        default:
          console.error(`[API Error ${status}]`, errorMessage)
      }
      
      return Promise.reject(apiError)
    } else if (error.request) {
      // Request made but no response received (network error)
      console.error('[API Network Error] No response received', error.request)
      
      return Promise.reject({
        status: null,
        message: 'Network error. Please check your connection and ensure the backend server is running.',
        isNetworkError: true,
        originalError: error,
      })
    } else {
      // Error setting up request
      console.error('[API Setup Error]', error.message)
      
      return Promise.reject({
        status: null,
        message: error.message || 'Failed to setup request',
        originalError: error,
      })
    }
  }
)

/**
 * Create a custom API instance with different timeout
 * Useful for endpoints that take longer (e.g., verification)
 * @param {number} timeout - Timeout in milliseconds (default: 60000 for 60 seconds)
 * @returns {AxiosInstance} Axios instance with custom timeout
 */
export function createApiWithTimeout(timeout = 60000) {
  const customApi = axios.create({
    baseURL: `${API_BASE_URL}${API_VERSION}`,
    timeout,
    headers: {
      'Content-Type': 'application/json',
      'Accept': 'application/json',
    },
  })
  
  // Add response interceptor to return data directly (like main api instance)
  customApi.interceptors.response.use(
    (response) => {
      // Return data directly (FastAPI returns data in response.data)
      return response.data
    },
    (error) => {
      // Handle errors the same way as main api instance
      if (error.response) {
        const { status, data } = error.response
        const errorMessage = data?.detail || data?.message || error.message || 'An error occurred'
        
        const apiError = {
          status,
          message: errorMessage,
          detail: data?.detail,
          data: data,
          url: error.config?.url,
          method: error.config?.method,
        }
        
        return Promise.reject(apiError)
      } else if (error.request) {
        return Promise.reject({
          status: null,
          message: 'Network error. Please check your connection and ensure the backend server is running.',
          isNetworkError: true,
          originalError: error,
        })
      } else {
        return Promise.reject({
          status: null,
          message: error.message || 'Failed to setup request',
          originalError: error,
        })
      }
    }
  )
  
  return customApi
}

/**
 * Helper function to handle API errors consistently
 * @param {Error} error - Error object from API call
 * @param {string} defaultMessage - Default error message if none found
 * @returns {string} User-friendly error message
 */
export function getErrorMessage(error, defaultMessage = 'An error occurred') {
  if (error?.message) {
    return error.message
  }
  if (error?.detail) {
    return error.detail
  }
  if (error?.data?.detail) {
    return error.data.detail
  }
  return defaultMessage
}

/**
 * Check if error is a network error
 * @param {Error} error - Error object
 * @returns {boolean} True if network error
 */
export function isNetworkError(error) {
  return error?.isNetworkError === true || (!error?.status && error?.message?.includes('Network'))
}

/**
 * Check if error is a timeout error
 * @param {Error} error - Error object
 * @returns {boolean} True if timeout error
 */
export function isTimeoutError(error) {
  return error?.status === 504 || error?.code === 'ECONNABORTED' || error?.message?.includes('timeout')
}

export default api
