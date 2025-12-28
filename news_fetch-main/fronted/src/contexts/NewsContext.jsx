import React, { createContext, useContext, useState, useCallback, useRef } from 'react'
import { newsService } from '../services/news'
import { getErrorMessage } from '../services/api'

/**
 * News Context for centralized news state management
 * Provides global state for articles, breaking news, filters, and pagination
 */

const NewsContext = createContext(null)

/**
 * NewsProvider Component
 * Provides news state and actions to child components
 */
export function NewsProvider({ children }) {
  // State
  const [articles, setArticles] = useState([])
  const [currentArticle, setCurrentArticle] = useState(null)
  const [breakingNews, setBreakingNews] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [filters, setFilters] = useState({
    category: null,
    sentiment: null,
    credibilityMin: null,
  })
  const [pagination, setPagination] = useState({
    limit: 20,
    offset: 0,
    hasMore: true,
  })

  // Refs to prevent duplicate requests
  const isLoadingRef = useRef(false)

  /**
   * Fetch news feed with optional parameters
   * @param {Object} params - Query parameters (category, limit, offset, sort, etc.)
   * @param {boolean} append - Whether to append to existing articles (default: false)
   */
  const fetchFeed = useCallback(async (params = {}, append = false) => {
    if (isLoadingRef.current && !append) return

    isLoadingRef.current = true
    setLoading(true)
    setError(null)

    try {
      // Merge with current filters and pagination
      const queryParams = {
        limit: pagination.limit,
        offset: append ? pagination.offset : 0,
        ...filters,
        ...params,
      }

      // Remove null/undefined values
      Object.keys(queryParams).forEach((key) => {
        if (queryParams[key] === null || queryParams[key] === undefined || queryParams[key] === '') {
          delete queryParams[key]
        }
      })

      const data = await newsService.getFeed(queryParams)

      if (append) {
        setArticles((prev) => [...prev, ...(data || [])])
        setPagination((prev) => ({
          ...prev,
          offset: prev.offset + (data?.length || 0),
          hasMore: (data || []).length === prev.limit,
        }))
      } else {
        setArticles(data || [])
        setPagination((prev) => ({
          ...prev,
          offset: data?.length || 0,
          hasMore: (data || []).length === prev.limit,
        }))
      }
    } catch (err) {
      const errorMessage = getErrorMessage(err, 'Failed to load news feed')
      setError(errorMessage)
      console.error('Error fetching news feed:', err)
    } finally {
      setLoading(false)
      isLoadingRef.current = false
    }
  }, [filters, pagination.limit])

  /**
   * Fetch single article by ID
   * @param {string} id - Article ID
   */
  const fetchArticle = useCallback(async (id) => {
    if (!id) {
      setError('Article ID is required')
      return
    }

    setLoading(true)
    setError(null)

    try {
      const data = await newsService.getArticle(id)
      setCurrentArticle(data)
    } catch (err) {
      const errorMessage = getErrorMessage(err, 'Failed to load article')
      setError(errorMessage)
      console.error('Error fetching article:', err)
      setCurrentArticle(null)
    } finally {
      setLoading(false)
    }
  }, [])

  /**
   * Search articles
   * @param {string} query - Search query
   * @param {Object} params - Additional search parameters
   */
  const search = useCallback(async (query, params = {}) => {
    if (!query || !query.trim()) {
      setError('Search query is required')
      return []
    }

    setLoading(true)
    setError(null)

    try {
      const data = await newsService.search(query, params)
      // Store search results in articles
      setArticles(data || [])
      setPagination((prev) => ({
        ...prev,
        offset: data?.length || 0,
        hasMore: false, // Search results typically don't support pagination
      }))
      return data || []
    } catch (err) {
      const errorMessage = getErrorMessage(err, 'Search failed')
      setError(errorMessage)
      console.error('Error searching articles:', err)
      return []
    } finally {
      setLoading(false)
    }
  }, [])

  /**
   * Fetch breaking news
   * @param {Object} params - Query parameters (priority, limit)
   */
  const fetchBreakingNews = useCallback(async (params = {}) => {
    setError(null)

    try {
      const data = await newsService.getBreakingNews(params)
      setBreakingNews(data || [])
      return data || []
    } catch (err) {
      const errorMessage = getErrorMessage(err, 'Failed to load breaking news')
      setError(errorMessage)
      console.error('Error fetching breaking news:', err)
      return []
    }
  }, [])

  /**
   * Load more articles (pagination)
   */
  const loadMore = useCallback(async () => {
    if (!pagination.hasMore || loading) return
    await fetchFeed({}, true)
  }, [pagination.hasMore, loading, fetchFeed])

  /**
   * Apply filters to news feed
   * @param {Object} newFilters - Filter object (category, sentiment, credibilityMin)
   */
  const applyFilters = useCallback((newFilters) => {
    setFilters((prev) => ({
      ...prev,
      ...newFilters,
    }))
    // Reset pagination when filters change
    setPagination((prev) => ({
      ...prev,
      offset: 0,
      hasMore: true,
    }))
  }, [])

  /**
   * Clear all filters
   */
  const clearFilters = useCallback(() => {
    setFilters({
      category: null,
      sentiment: null,
      credibilityMin: null,
    })
    setPagination((prev) => ({
      ...prev,
      offset: 0,
      hasMore: true,
    }))
  }, [])

  /**
   * Clear current article
   */
  const clearCurrentArticle = useCallback(() => {
    setCurrentArticle(null)
  }, [])

  /**
   * Set pagination limit
   * @param {number} limit - Items per page
   */
  const setPaginationLimit = useCallback((limit) => {
    setPagination((prev) => ({
      ...prev,
      limit: limit || 20,
      offset: 0,
      hasMore: true,
    }))
  }, [])

  // Context value
  const value = {
    // State
    articles,
    currentArticle,
    breakingNews,
    loading,
    error,
    filters,
    pagination,

    // Actions
    fetchFeed,
    fetchArticle,
    search,
    fetchBreakingNews,
    loadMore,
    applyFilters,
    clearFilters,
    clearCurrentArticle,
    setPaginationLimit,
  }

  return <NewsContext.Provider value={value}>{children}</NewsContext.Provider>
}

/**
 * useNews Hook
 * Custom hook to access news context
 * @returns {Object} News context value with state and actions
 */
export function useNews() {
  const context = useContext(NewsContext)
  if (!context) {
    throw new Error('useNews must be used within a NewsProvider')
  }
  return context
}

export default NewsContext

