import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { newsService } from '../../services/news'
import { getErrorMessage } from '../../services/api'
import { BREAKING_NEWS_PRIORITY } from '../../constants/news'
import './BreakingNewsList.css'

/**
 * BreakingNewsList Component
 * Displays breaking news articles with priority-based sorting
 * 
 * @param {Object} props - Component props
 * @param {string} [props.priority] - Filter by priority: "critical", "high", or "medium"
 * @param {number} [props.limit=50] - Number of items to display (1-50)
 * @param {number} [props.refreshInterval=60000] - Refresh interval in milliseconds (default: 60s)
 * @param {Function} [props.onArticleClick] - Callback when article is clicked
 */
function BreakingNewsList({
  priority = null,
  limit = 50,
  refreshInterval = 60000,
  onArticleClick,
}) {
  const navigate = useNavigate()
  const [breakingNews, setBreakingNews] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const fetchBreakingNews = async () => {
    try {
      setError(null)
      const params = { limit }
      if (priority) {
        params.priority = priority
      }
      const data = await newsService.getBreakingNews(params)
      // Backend returns array directly or wrapped in breaking_news
      const newsList = Array.isArray(data) ? data : data?.breaking_news || []
      
      // Sort by priority (critical > high > medium) then by time
      const priorityOrder = {
        [BREAKING_NEWS_PRIORITY.CRITICAL]: 3,
        [BREAKING_NEWS_PRIORITY.HIGH]: 2,
        [BREAKING_NEWS_PRIORITY.MEDIUM]: 1,
      }
      
      const sorted = newsList.sort((a, b) => {
        const priorityDiff = (priorityOrder[b.priority] || 0) - (priorityOrder[a.priority] || 0)
        if (priorityDiff !== 0) return priorityDiff
        // If same priority, sort by id (newer first)
        return b.id - a.id
      })
      
      setBreakingNews(sorted)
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
  }, [priority, limit, refreshInterval])

  const handleClick = (news) => {
    if (onArticleClick) {
      onArticleClick(news)
      return
    }

    // Default: Try to navigate to article
    // Since breaking news doesn't have article_id, search for it
    newsService
      .search(news.title, { limit: 5 })
      .then((results) => {
        const match = results.find(
          (article) =>
            article.is_breaking &&
            (article.title.toLowerCase() === news.title.toLowerCase() ||
              article.title.toLowerCase().includes(news.title.toLowerCase().substring(0, 30)))
        )
        if (match) {
          navigate(`/article/${match.id}`)
        } else if (results.length > 0) {
          navigate(`/article/${results[0].id}`)
        } else {
          navigate('/news')
        }
      })
      .catch(() => {
        navigate('/news')
      })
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

  const getPriorityLabel = (priority) => {
    switch (priority) {
      case BREAKING_NEWS_PRIORITY.CRITICAL:
        return 'CRITICAL'
      case BREAKING_NEWS_PRIORITY.HIGH:
        return 'HIGH'
      default:
        return 'MEDIUM'
    }
  }

  const getCredibilityClass = (credibility) => {
    if (credibility >= 70) return 'credibility-high'
    if (credibility >= 40) return 'credibility-medium'
    return 'credibility-low'
  }

  if (loading && breakingNews.length === 0) {
    return (
      <div className="breaking-news-list-loading">
        <div className="loading-spinner" />
        <p>Loading breaking news...</p>
      </div>
    )
  }

  if (error && breakingNews.length === 0) {
    return (
      <div className="breaking-news-list-error">
        <p>⚠️ {error}</p>
        <button onClick={fetchBreakingNews} className="retry-button">
          Retry
        </button>
      </div>
    )
  }

  if (breakingNews.length === 0) {
    return (
      <div className="breaking-news-list-empty">
        <p>No breaking news available</p>
      </div>
    )
  }

  return (
    <div className="breaking-news-list">
      <div className="breaking-news-list-header">
        <h3 className="breaking-news-list-title">Breaking News</h3>
        {priority && (
          <span className="priority-filter-badge">{getPriorityLabel(priority)}</span>
        )}
      </div>

      <div className="breaking-news-items">
        {breakingNews.map((news) => (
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
            <div className="breaking-news-item-icon">
              {getPriorityIcon(news.priority)}
            </div>

            <div className="breaking-news-item-content">
              <div className="breaking-news-item-header">
                <span className="breaking-news-priority-badge">
                  {getPriorityLabel(news.priority)}
                </span>
                <span className="breaking-news-time">{news.time}</span>
              </div>

              <h4 className="breaking-news-item-title">{news.title}</h4>

              <div className="breaking-news-item-footer">
                <span className="breaking-news-source">{news.source}</span>
                <span className={`breaking-news-credibility ${getCredibilityClass(news.credibility)}`}>
                  {news.credibility}% credible
                </span>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

export default BreakingNewsList

