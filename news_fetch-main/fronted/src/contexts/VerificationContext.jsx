import React, { createContext, useContext, useState, useCallback, useRef } from 'react'
import { verificationService } from '../services/verification'
import { getErrorMessage } from '../services/api'

/**
 * Verification Context for centralized verification state management
 * Provides global state for verification results, history, loading, and errors
 */

const VerificationContext = createContext(null)

/**
 * VerificationProvider Component
 * Provides verification state and actions to child components
 */
export function VerificationProvider({ children }) {
  // State
  const [currentResult, setCurrentResult] = useState(null)
  const [history, setHistory] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  // Refs to prevent duplicate requests
  const isLoadingRef = useRef(false)

  /**
   * Verify news article
   * @param {Object} input - Verification input { type: "url"|"text", content: string }
   * @returns {Promise<Object>} Verification result
   */
  const verify = useCallback(async (input) => {
    if (isLoadingRef.current) return null

    isLoadingRef.current = true
    setLoading(true)
    setError(null)

    try {
      const result = await verificationService.verify(input)
      
      // Set as current result
      setCurrentResult(result)
      
      // Add to history (keep last 10)
      setHistory((prev) => {
        const updated = [result, ...prev.filter((item) => item.id !== result.id)]
        return updated.slice(0, 10) // Keep only last 10 verifications
      })

      return result
    } catch (err) {
      const errorMessage = getErrorMessage(err, 'Verification failed')
      setError(errorMessage)
      console.error('Error verifying news:', err)
      setCurrentResult(null)
      return null
    } finally {
      setLoading(false)
      isLoadingRef.current = false
    }
  }, [])

  /**
   * Fetch verification result by ID
   * @param {string} id - Verification ID
   * @returns {Promise<Object>} Verification result
   */
  const fetchVerification = useCallback(async (id) => {
    if (!id) {
      setError('Verification ID is required')
      return null
    }

    if (isLoadingRef.current) return null

    isLoadingRef.current = true
    setLoading(true)
    setError(null)

    try {
      const result = await verificationService.getVerification(id)
      
      // Set as current result
      setCurrentResult(result)
      
      // Add to history if not already present
      setHistory((prev) => {
        const exists = prev.find((item) => item.id === result.id)
        if (exists) {
          return prev
        }
        const updated = [result, ...prev]
        return updated.slice(0, 10) // Keep only last 10
      })

      return result
    } catch (err) {
      const errorMessage = getErrorMessage(err, 'Failed to fetch verification')
      setError(errorMessage)
      console.error('Error fetching verification:', err)
      setCurrentResult(null)
      return null
    } finally {
      setLoading(false)
      isLoadingRef.current = false
    }
  }, [])

  /**
   * Clear current result
   */
  const clearCurrentResult = useCallback(() => {
    setCurrentResult(null)
    setError(null)
  }, [])

  /**
   * Clear error
   */
  const clearError = useCallback(() => {
    setError(null)
  }, [])

  /**
   * Clear history
   */
  const clearHistory = useCallback(() => {
    setHistory([])
  }, [])

  // Context value
  const value = {
    // State
    currentResult,
    history,
    loading,
    error,

    // Actions
    verify,
    fetchVerification,
    clearCurrentResult,
    clearError,
    clearHistory,
  }

  return <VerificationContext.Provider value={value}>{children}</VerificationContext.Provider>
}

/**
 * useVerification Hook
 * Custom hook to access verification context
 * @returns {Object} Verification context value with state and actions
 */
export function useVerification() {
  const context = useContext(VerificationContext)
  if (!context) {
    throw new Error('useVerification must be used within a VerificationProvider')
  }
  return context
}

export default VerificationContext

