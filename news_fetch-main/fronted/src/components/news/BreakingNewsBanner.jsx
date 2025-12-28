import React, { useState, useEffect, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import { newsService } from '../../services/news'
import { getErrorMessage } from '../../services/api'
import { BREAKING_NEWS_PRIORITY } from '../../constants/news'
import './BreakingNewsBanner.css'

/**
 * BreakingNewsBanner Component
 * Displays breaking news alerts with priority-based styling
 * 
 * @param {Object} props - Component props
 * @param {Function} [props.onArticleClick] - Callback when breaking news is clicked
 * @param {number} [props.refreshInterval=60000] - Refresh interval in milliseconds (default: 60s)
 * @param {boolean} [props.autoDismiss=true] - Auto-dismiss after timeout
 * @param {number} [props.dismissTimeout=10000] - Auto-dismiss timeout in milliseconds (default: 10s)
 */
function BreakingNewsBanner({
  onArticleClick,
  refreshInterval = 60000,
  autoDismiss = true,
  dismissTimeout = 10000,
}) {
  const navigate = useNavigate()
  const [breakingNews, setBreakingNews] = useState([])
  const [loading, setLoading] = useState(true)
  const [dismissed, setDismissed] = useState(new Set())
  const [error, setError] = useState(null)
  const timersRef = useRef(new Map())

  const fetchBreakingNews = async () => {
    try {
      setError(null)
      const data = await newsService.getLatestBreaking({ limit: 5 })
      setBreakingNews(data || [])
    } catch (err) {
      const errorMessage = getErrorMessage(err, 'Failed to load breaking news')
      setError(errorMessage)
      console.error('Error fetching breaking news:', err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchBreakingNews()

    // Set up auto-refresh
    const interval = setInterval(fetchBreakingNews, refreshInterval)

    return () => clearInterval(interval)
  }, [refreshInterval])

  const handleDismiss = (id) => {
    setDismissed((prev) => new Set([...prev, id]))
  }

  const handleClick = async (news) => {
    if (onArticleClick) {
      onArticleClick(news)
      return
    }

    // Default: Try to find and navigate to the article
    try {
      // First, try to get breaking news from feed (more efficient)
      // Get recent breaking news and find matching title
      const feedResults = await newsService.getFeed({ 
        limit: 50, 
        sort: 'published_at' 
      })
      
      // Find exact match by title
      const matchingArticle = feedResults.find(
        (article) => 
          article.is_breaking && 
          article.title.toLowerCase() === news.title.toLowerCase()
      )

      if (matchingArticle) {
        navigate(`/article/${matchingArticle.id}`)
        return
      }

      // Fallback: Search by title if not found in feed
      const searchResults = await newsService.search(news.title, { limit: 10 })
      
      // Find breaking news match
      const breakingMatch = searchResults.find(
        (article) => 
          article.is_breaking &&
          (article.title.toLowerCase() === news.title.toLowerCase() ||
           article.title.toLowerCase().includes(news.title.toLowerCase().substring(0, 30)))
      )

      if (breakingMatch) {
        navigate(`/article/${breakingMatch.id}`)
      } else if (searchResults.length > 0) {
        // Fallback: navigate to first search result
        navigate(`/article/${searchResults[0].id}`)
      } else {
        // If no results, navigate to news feed
        navigate('/news')
      }
    } catch (err) {
      console.error('Error finding article for breaking news:', err)
      // Fallback: navigate to news feed
      navigate('/news')
    }
  }

  const getPriorityClass = (priority) => {
    switch (priority) {
      case BREAKING_NEWS_PRIORITY.CRITICAL:
        return 'priority-critical'
      case BREAKING_NEWS_PRIORITY.HIGH:
        return 'priority-high'
      default:
        return 'priority-medium'
    }
  }

  const getPriorityIcon = (priority) => {
    switch (priority) {
      case BREAKING_NEWS_PRIORITY.CRITICAL:
        return '🚨'
      case BREAKING_NEWS_PRIORITY.HIGH:
        return '⚠️'
      default:
        return '📢'
    }
  }

  // Auto-dismiss logic with proper cleanup
  useEffect(() => {
    // Clear all existing timers
    timersRef.current.forEach((timer) => clearTimeout(timer))
    timersRef.current.clear()

    if (autoDismiss && breakingNews.length > 0) {
      breakingNews.forEach((news) => {
        if (!dismissed.has(news.id)) {
          const timer = setTimeout(() => {
            handleDismiss(news.id)
            timersRef.current.delete(news.id)
          }, dismissTimeout)
          
          timersRef.current.set(news.id, timer)
        }
      })
    }

    // Cleanup function
    return () => {
      timersRef.current.forEach((timer) => clearTimeout(timer))
      timersRef.current.clear()
    }
  }, [breakingNews, autoDismiss, dismissTimeout, dismissed])

  // Filter out dismissed items
  const visibleNews = breakingNews.filter((news) => !dismissed.has(news.id))

  if (loading && visibleNews.length === 0) {
    return null
  }

  if (error && visibleNews.length === 0) {
    return null // Don't show error banner, just fail silently
  }

  if (visibleNews.length === 0) {
    return null
  }

  return (
    <div className="breaking-news-banner">
      {visibleNews.map((news) => (
        <div
          key={news.id}
          className={`breaking-news-item ${getPriorityClass(news.priority)}`}
          onClick={() => handleClick(news)}
          role="button"
          tabIndex={0}
          onKeyDown={(e) => {
            if (e.key === 'Enter' || e.key === ' ') {
              e.preventDefault()
              handleClick(news)
            }
          }}
        >
          <div className="breaking-news-content">
            <span className="breaking-news-icon">
              {getPriorityIcon(news.priority)}
            </span>
            <div className="breaking-news-text">
              <span className="breaking-news-label">BREAKING</span>
              <span className="breaking-news-title">{news.title}</span>
              <span className="breaking-news-meta">
                {news.source} • {news.time}
              </span>
            </div>
          </div>
          <button
            className="breaking-news-dismiss"
            onClick={(e) => {
              e.stopPropagation()
              handleDismiss(news.id)
            }}
            aria-label="Dismiss"
          >
            ×
          </button>
        </div>
      ))}
    </div>
  )
}

export default BreakingNewsBanner
