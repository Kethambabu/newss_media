import React, { createContext, useContext, useState, useCallback, useRef, useEffect } from 'react'
import { analyticsService } from '../services/analytics'
import { getErrorMessage } from '../services/api'

/**
 * Analytics Context for centralized analytics state management
 * Provides global state for statistics, trends, sentiment, categories, and charts
 */

const AnalyticsContext = createContext(null)

/**
 * AnalyticsProvider Component
 * Provides analytics state and actions to child components
 */
export function AnalyticsProvider({ children }) {
  // State
  const [stats, setStats] = useState([])
  const [trends, setTrends] = useState([])
  const [sentiment, setSentiment] = useState(null)
  const [categories, setCategories] = useState([])
  const [trendChart, setTrendChart] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [lastUpdated, setLastUpdated] = useState(null)

  // Refs to prevent duplicate requests
  const isLoadingRef = useRef(false)

  /**
   * Fetch dashboard statistics
   */
  const fetchStats = useCallback(async () => {
    if (isLoadingRef.current) return

    isLoadingRef.current = true
    setLoading(true)
    setError(null)

    try {
      const data = await analyticsService.getStats()
      setStats(data || [])
      setLastUpdated(new Date())
    } catch (err) {
      const errorMessage = getErrorMessage(err, 'Failed to load statistics')
      setError(errorMessage)
      console.error('Error fetching stats:', err)
    } finally {
      setLoading(false)
      isLoadingRef.current = false
    }
  }, [])

  /**
   * Fetch trending topics
   */
  const fetchTrends = useCallback(async () => {
    setError(null)

    try {
      const data = await analyticsService.getTrends()
      // Backend returns { topics: [...] } or just array
      const topics = data?.topics || data || []
      setTrends(topics)
    } catch (err) {
      const errorMessage = getErrorMessage(err, 'Failed to load trending topics')
      setError(errorMessage)
      console.error('Error fetching trends:', err)
    }
  }, [])

  /**
   * Fetch sentiment analysis
   */
  const fetchSentiment = useCallback(async () => {
    setError(null)

    try {
      const data = await analyticsService.getSentiment()
      setSentiment(data)
    } catch (err) {
      const errorMessage = getErrorMessage(err, 'Failed to load sentiment analysis')
      setError(errorMessage)
      console.error('Error fetching sentiment:', err)
    }
  }, [])

  /**
   * Fetch category distribution
   */
  const fetchCategories = useCallback(async () => {
    setError(null)

    try {
      const data = await analyticsService.getCategories()
      // Backend returns { categories: [...] } or just array
      const categoriesData = data?.categories || data || []
      setCategories(categoriesData)
    } catch (err) {
      const errorMessage = getErrorMessage(err, 'Failed to load category distribution')
      setError(errorMessage)
      console.error('Error fetching categories:', err)
    }
  }, [])

  /**
   * Fetch trend chart data
   */
  const fetchTrendChart = useCallback(async () => {
    setError(null)

    try {
      const data = await analyticsService.getTrendChart()
      // Backend returns { data: [...] } or just array
      const chartData = data?.data || data || []
      setTrendChart(chartData)
    } catch (err) {
      const errorMessage = getErrorMessage(err, 'Failed to load trend chart data')
      setError(errorMessage)
      console.error('Error fetching trend chart:', err)
    }
  }, [])

  /**
   * Fetch all analytics data
   */
  const fetchAll = useCallback(async () => {
    setLoading(true)
    setError(null)

    try {
      await Promise.all([
        fetchStats(),
        fetchTrends(),
        fetchSentiment(),
        fetchCategories(),
        fetchTrendChart(),
      ])
      setLastUpdated(new Date())
    } catch (err) {
      const errorMessage = getErrorMessage(err, 'Failed to load analytics data')
      setError(errorMessage)
      console.error('Error fetching all analytics:', err)
    } finally {
      setLoading(false)
    }
  }, [fetchStats, fetchTrends, fetchSentiment, fetchCategories, fetchTrendChart])

  // Context value
  const value = {
    // State
    stats,
    trends,
    sentiment,
    categories,
    trendChart,
    loading,
    error,
    lastUpdated,

    // Actions
    fetchStats,
    fetchTrends,
    fetchSentiment,
    fetchCategories,
    fetchTrendChart,
    fetchAll,
  }

  return <AnalyticsContext.Provider value={value}>{children}</AnalyticsContext.Provider>
}

/**
 * useAnalytics Hook
 * Custom hook to access analytics context
 * @returns {Object} Analytics context value with state and actions
 */
export function useAnalytics() {
  const context = useContext(AnalyticsContext)
  if (!context) {
    throw new Error('useAnalytics must be used within an AnalyticsProvider')
  }
  return context
}

export default AnalyticsContext

