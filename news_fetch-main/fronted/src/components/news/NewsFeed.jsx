import React, { useState, useEffect, useRef, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import NewsCard from './NewsCard'
import { newsService } from '../../services/news'
import { getErrorMessage, isNetworkError } from '../../services/api'
import { NEWS_CATEGORIES, SENTIMENT_TYPES } from '../../constants/news'
import './NewsFeed.css'

/**
 * NewsFeed Component
 * Displays list of NewsCard components with filtering, sorting, and pagination
 * Supports both "Load More" button and infinite scroll
 * 
 * @param {Object} props - Component props
 * @param {Function} [props.onArticleClick] - Callback when article is clicked (optional, defaults to navigation)
 * @param {Object} [props.initialFilters] - Initial filter values
 * @param {number} [props.itemsPerPage=20] - Number of items per page
 * @param {boolean} [props.enableInfiniteScroll=false] - Enable infinite scroll instead of "Load More" button
 */
function NewsFeed({
  onArticleClick,
  initialFilters = {},
  itemsPerPage = 20,
  enableInfiniteScroll = false,
}) {
  const navigate = useNavigate()
  const [articles, setArticles] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [hasMore, setHasMore] = useState(true)
  const [offset, setOffset] = useState(0)
  const observerTarget = useRef(null)
  const isLoadingRef = useRef(false)

  // Filters
  const [filters, setFilters] = useState({
    category: initialFilters.category || null,
    sentiment: initialFilters.sentiment || null,
    credibility_min: initialFilters.credibility_min || null,
    sort: initialFilters.sort || 'published_at',
    ...initialFilters,
  })

  // Fetch articles
  const fetchArticles = useCallback(async (reset = false) => {
    if (isLoadingRef.current && !reset) return

    isLoadingRef.current = true
    setLoading(true)
    setError(null)

    try {
      const currentOffset = reset ? 0 : offset
      const params = {
        limit: itemsPerPage,
        offset: currentOffset,
        ...filters,
      }

      // Remove null/undefined values
      Object.keys(params).forEach((key) => {
        if (params[key] === null || params[key] === undefined || params[key] === '') {
          delete params[key]
        }
      })

      const data = await newsService.getFeed(params)

      if (reset) {
        setArticles(data || [])
        setOffset(itemsPerPage)
      } else {
        setArticles((prev) => [...prev, ...(data || [])])
        setOffset((prev) => prev + itemsPerPage)
      }

      setHasMore((data || []).length === itemsPerPage)
    } catch (err) {
      const errorMessage = getErrorMessage(err, 'Failed to load news feed')
      setError(errorMessage)
      console.error('Error fetching news feed:', err)
    } finally {
      setLoading(false)
      isLoadingRef.current = false
    }
  }, [offset, itemsPerPage, filters])

  // Initial load
  useEffect(() => {
    fetchArticles(true)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  // Reload when filters change
  useEffect(() => {
    setOffset(0)
    setHasMore(true)
    fetchArticles(true)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [filters.category, filters.sentiment, filters.credibility_min, filters.sort])

  const handleLoadMore = () => {
    if (!loading && hasMore) {
      fetchArticles(false)
    }
  }

  const handleFilterChange = (key, value) => {
    setFilters((prev) => ({
      ...prev,
      [key]: value === '' ? null : value,
    }))
  }

  const hasActiveFilters = () => {
    return filters.category || filters.sentiment || filters.credibility_min || filters.sort !== 'published_at'
  }

  const clearFilters = () => {
    setFilters({
      category: null,
      sentiment: null,
      credibility_min: null,
      sort: 'published_at',
    })
  }

  const handleArticleClick = useCallback((articleId) => {
    if (onArticleClick) {
      onArticleClick(articleId)
    } else {
      // Default: navigate to article detail page
      navigate(`/article/${articleId}`)
    }
  }, [navigate, onArticleClick])

  // Infinite scroll observer
  useEffect(() => {
    if (!enableInfiniteScroll || !hasMore || loading) return

    const observer = new IntersectionObserver(
      (entries) => {
        if (entries[0].isIntersecting && hasMore && !loading) {
          fetchArticles(false)
        }
      },
      { threshold: 0.1 }
    )

    const currentTarget = observerTarget.current
    if (currentTarget) {
      observer.observe(currentTarget)
    }

    return () => {
      if (currentTarget) {
        observer.unobserve(currentTarget)
      }
    }
  }, [enableInfiniteScroll, hasMore, loading, fetchArticles])

  if (error && articles.length === 0) {
    return (
      <div className="news-feed-error">
        <p>Error loading news feed</p>
        <p className="error-message">{error}</p>
        {isNetworkError(error) && (
          <p className="error-hint">Please check your connection and ensure the backend server is running.</p>
        )}
        <button onClick={() => fetchArticles(true)} className="retry-button">
          Retry
        </button>
      </div>
    )
  }

  return (
    <div className="news-feed">
      {/* Filters */}
      <div className="news-feed-filters">
        <select
          value={filters.category || ''}
          onChange={(e) => handleFilterChange('category', e.target.value)}
          className="filter-select"
          aria-label="Filter by category"
        >
          <option value="">All Categories</option>
          {NEWS_CATEGORIES.map((category) => (
            <option key={category} value={category}>
              {category}
            </option>
          ))}
        </select>

        <select
          value={filters.sentiment || ''}
          onChange={(e) => handleFilterChange('sentiment', e.target.value)}
          className="filter-select"
          aria-label="Filter by sentiment"
        >
          <option value="">All Sentiments</option>
          <option value={SENTIMENT_TYPES.POSITIVE}>Positive</option>
          <option value={SENTIMENT_TYPES.NEUTRAL}>Neutral</option>
          <option value={SENTIMENT_TYPES.NEGATIVE}>Negative</option>
        </select>

        <select
          value={filters.sort || 'published_at'}
          onChange={(e) => handleFilterChange('sort', e.target.value)}
          className="filter-select"
          aria-label="Sort articles"
        >
          <option value="published_at">Sort by Date</option>
          <option value="created_at">Sort by Created</option>
          <option value="credibility_score">Sort by Credibility</option>
        </select>

        <input
          type="number"
          min="0"
          max="100"
          placeholder="Min Credibility"
          value={filters.credibility_min || ''}
          onChange={(e) => {
            const value = e.target.value
            handleFilterChange('credibility_min', value ? parseInt(value, 10) : null)
          }}
          onBlur={(e) => {
            const value = parseInt(e.target.value, 10)
            if (isNaN(value)) {
              handleFilterChange('credibility_min', null)
            } else if (value < 0) {
              handleFilterChange('credibility_min', 0)
            } else if (value > 100) {
              handleFilterChange('credibility_min', 100)
            }
          }}
          className="filter-input"
          aria-label="Minimum credibility score"
        />

        {hasActiveFilters() && (
          <button
            onClick={clearFilters}
            className="filter-clear-button"
            aria-label="Clear all filters"
          >
            Clear Filters
          </button>
        )}
      </div>

      {/* Articles Grid */}
      {articles.length > 0 ? (
        <>
          <div className="news-feed-grid">
            {articles.map((article) => (
              <NewsCard
                key={article.id}
                {...article}
                onClick={handleArticleClick}
              />
            ))}
          </div>

          {/* Load More Button (if infinite scroll is disabled) */}
          {!enableInfiniteScroll && hasMore && (
            <div className="news-feed-load-more">
              <button
                onClick={handleLoadMore}
                disabled={loading}
                className="load-more-button"
              >
                {loading ? 'Loading...' : 'Load More'}
              </button>
            </div>
          )}

          {/* Infinite Scroll Observer Target */}
          {enableInfiniteScroll && hasMore && (
            <div ref={observerTarget} className="news-feed-observer-target">
              {loading && <div className="loading-spinner-small" />}
            </div>
          )}

          {!hasMore && articles.length > 0 && (
            <div className="news-feed-end">
              <p>No more articles to load</p>
            </div>
          )}
        </>
      ) : !loading ? (
        <div className="news-feed-empty">
          <p>No articles found</p>
          <p className="empty-hint">Try adjusting your filters</p>
        </div>
      ) : null}

      {/* Loading State */}
      {loading && articles.length === 0 && (
        <div className="news-feed-loading">
          <div className="loading-spinner" />
          <p>Loading articles...</p>
        </div>
      )}

      {/* Error State (with existing articles) */}
      {error && articles.length > 0 && (
        <div className="news-feed-error-inline">
          <p>{error}</p>
          <button onClick={() => fetchArticles(false)} className="retry-button-small">
            Retry
          </button>
        </div>
      )}
    </div>
  )
}

export default NewsFeed
