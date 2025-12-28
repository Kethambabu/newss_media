import { useMemo } from 'react'
import { useNews as useNewsContextInternal } from '../contexts/NewsContext'

/**
 * useNews Hook (Composable)
 * Provides a clean interface for accessing news state and actions
 * Matches the composable pattern from the implementation plan
 * 
 * @returns {Object} News state and actions
 * @returns {Array} articles - Array of news articles
 * @returns {boolean} loading - Loading state
 * @returns {string|null} error - Error message
 * @returns {Function} loadMore - Load more articles (pagination)
 * @returns {Function} applyFilters - Apply filters to news feed
 * @returns {Function} clearFilters - Clear all filters
 * @returns {Function} fetchFeed - Fetch news feed with optional parameters
 * @returns {Function} fetchArticle - Fetch single article by ID
 * @returns {Function} search - Search articles by query
 */
export function useNews() {
  const store = useNewsContextInternal()

  // Memoize computed values for performance (similar to Vue's computed)
  const articles = useMemo(() => store.articles, [store.articles])
  const loading = useMemo(() => store.loading, [store.loading])
  const error = useMemo(() => store.error, [store.error])

  /**
   * Load more articles (pagination)
   * @returns {Promise<void>}
   */
  const loadMore = async () => {
    await store.loadMore()
  }

  /**
   * Apply filters to news feed
   * @param {Object} filters - Filter object (category, sentiment, credibilityMin)
   */
  const applyFilters = (filters) => {
    store.applyFilters(filters)
  }

  /**
   * Clear all filters
   */
  const clearFilters = () => {
    store.clearFilters()
  }

  /**
   * Fetch news feed with optional parameters
   * @param {Object} [params={}] - Query parameters
   * @returns {Promise<void>}
   */
  const fetchFeed = async (params = {}) => {
    await store.fetchFeed(params, false)
  }

  /**
   * Fetch single article by ID
   * @param {string} id - Article ID
   * @returns {Promise<void>}
   */
  const fetchArticle = async (id) => {
    await store.fetchArticle(id)
  }

  /**
   * Search articles by query
   * @param {string} query - Search query
   * @param {Object} [params={}] - Additional search parameters
   * @returns {Promise<Array>} Search results
   */
  const search = async (query, params = {}) => {
    return await store.search(query, params)
  }

  return {
    // State (computed-like values)
    articles,
    loading,
    error,
    
    // Helper functions
    loadMore,
    applyFilters,
    clearFilters,
    
    // Store actions
    fetchFeed,
    fetchArticle,
    search,
    
    // Additional state (for components that need more)
    currentArticle: store.currentArticle,
    breakingNews: store.breakingNews,
    filters: store.filters,
    pagination: store.pagination,
    
    // Additional actions (for advanced usage)
    fetchBreakingNews: store.fetchBreakingNews,
    clearCurrentArticle: store.clearCurrentArticle,
    setPaginationLimit: store.setPaginationLimit,
  }
}

