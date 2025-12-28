import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { newsService } from '../../services/news'
import { getErrorMessage } from '../../services/api'
import { formatCredibilityScore } from '../../utils/formatters'
import { SENTIMENT_TYPES } from '../../constants/news'
import NewsCard from './NewsCard'
import './ArticleDetail.css'

/**
 * ArticleDetail Component
 * Full article view with all metadata and analysis results
 * 
 * @param {Object} props - Component props
 * @param {string} props.articleId - Article ID to display
 * @param {Function} [props.onClose] - Callback when closing the detail view
 */
function ArticleDetail({ articleId, onClose }) {
  const navigate = useNavigate()
  const [article, setArticle] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [imageError, setImageError] = useState(false)
  const [relatedArticles, setRelatedArticles] = useState([])
  const [loadingRelated, setLoadingRelated] = useState(false)

  useEffect(() => {
    if (articleId) {
      fetchArticle()
    }
  }, [articleId])

  useEffect(() => {
    if (article) {
      fetchRelatedArticles()
    }
  }, [article])

  const fetchArticle = async () => {
    setLoading(true)
    setError(null)

    try {
      const data = await newsService.getArticle(articleId)
      setArticle(data)
    } catch (err) {
      const errorMessage = getErrorMessage(err, 'Failed to load article')
      setError(errorMessage)
      console.error('Error fetching article:', err)
    } finally {
      setLoading(false)
    }
  }

  const fetchRelatedArticles = async () => {
    if (!article) return

    setLoadingRelated(true)
    try {
      // Fetch articles from the same category, excluding current article
      const params = {
        category: article.category,
        limit: 6,
        offset: 0,
        sort: 'published_at',
      }
      const articles = await newsService.getFeed(params)
      // Filter out the current article and limit to 6
      const related = articles
        .filter((a) => a.id !== article.id)
        .slice(0, 6)
      setRelatedArticles(related)
    } catch (err) {
      console.error('Error fetching related articles:', err)
      // Don't show error to user, just log it
    } finally {
      setLoadingRelated(false)
    }
  }

  const handleShare = async () => {
    if (!article) return

    const shareData = {
      title: article.title,
      text: article.summary,
      url: article.article_url || window.location.href,
    }

    // Try Web Share API first
    if (navigator.share) {
      try {
        await navigator.share(shareData)
        return
      } catch (err) {
        if (err.name !== 'AbortError') {
          console.error('Error sharing:', err)
        }
        // Fall through to clipboard fallback
      }
    }

    // Fallback: copy to clipboard
    try {
      const urlToShare = article.article_url || window.location.href
      await navigator.clipboard.writeText(urlToShare)
      // Show a temporary notification
      const notification = document.createElement('div')
      notification.textContent = 'Link copied to clipboard!'
      notification.style.cssText =
        'position: fixed; top: 20px; right: 20px; background: #10b981; color: white; padding: 1rem 1.5rem; border-radius: 6px; z-index: 10000; box-shadow: 0 4px 6px rgba(0,0,0,0.1);'
      document.body.appendChild(notification)
      setTimeout(() => {
        document.body.removeChild(notification)
      }, 3000)
    } catch (err) {
      console.error('Error copying to clipboard:', err)
      alert('Unable to share. Please copy the URL manually.')
    }
  }

  const handleRelatedArticleClick = (relatedArticleId) => {
    navigate(`/article/${relatedArticleId}`)
    // Scroll to top when navigating to new article
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  if (loading) {
    return (
      <div className="article-detail-loading">
        <div className="loading-spinner" />
        <p>Loading article...</p>
      </div>
    )
  }

  if (error) {
    return (
      <div className="article-detail-error">
        <p>Error loading article</p>
        <p className="error-message">{error}</p>
        <button onClick={fetchArticle} className="retry-button">
          Retry
        </button>
        {onClose && (
          <button onClick={onClose} className="close-button">
            Close
          </button>
        )}
      </div>
    )
  }

  if (!article) {
    return (
      <div className="article-detail-empty">
        <p>Article not found</p>
        {onClose && (
          <button onClick={onClose} className="close-button">
            Close
          </button>
        )}
      </div>
    )
  }

  const credibility = formatCredibilityScore(article.credibility_score || 0)

  const getSentimentClass = () => {
    switch (article.sentiment) {
      case SENTIMENT_TYPES.POSITIVE:
        return 'sentiment-positive'
      case SENTIMENT_TYPES.NEGATIVE:
        return 'sentiment-negative'
      default:
        return 'sentiment-neutral'
    }
  }

  return (
    <div className="article-detail">
      {onClose && (
        <button onClick={onClose} className="article-detail-close" aria-label="Close">
          ×
        </button>
      )}

      {/* Header */}
      <div className="article-detail-header">
        <div className="article-detail-badges">
          {article.is_breaking && (
            <span className="badge badge-breaking">🔴 Breaking News</span>
          )}
          {article.is_trending && (
            <span className="badge badge-trending">🔥 Trending</span>
          )}
          <span className={`badge badge-sentiment ${getSentimentClass()}`}>
            {article.sentiment}
          </span>
        </div>

        <div className="article-detail-meta">
          <span className="article-detail-source">{article.source}</span>
          <span className="article-detail-category">{article.category}</span>
          <span className="article-detail-timestamp">{article.timestamp}</span>
        </div>
      </div>

      {/* Image */}
      {article.image_url && !imageError && (
        <div className="article-detail-image">
          <img
            src={article.image_url}
            alt={article.title}
            onError={() => setImageError(true)}
          />
        </div>
      )}

      {/* Title */}
      <h1 className="article-detail-title">{article.title}</h1>

      {/* Credibility Score */}
      <div className="article-detail-credibility">
        <div className="credibility-header">
          <span className={`credibility-label ${credibility.color}`}>
            {credibility.label} Credibility
          </span>
          <span className="credibility-score">{article.credibility_score}%</span>
        </div>
        <div className="credibility-bar">
          <div
            className={`credibility-fill credibility-${credibility.color}`}
            style={{ width: `${article.credibility_score}%` }}
          />
        </div>
      </div>

      {/* Summary */}
      <div className="article-detail-summary">
        <h2>Summary</h2>
        <p>{article.summary}</p>
      </div>

      {/* Actions */}
      <div className="article-detail-actions">
        {article.article_url && (
          <a
            href={article.article_url}
            target="_blank"
            rel="noopener noreferrer"
            className="article-detail-link"
          >
            Read Full Article →
          </a>
        )}
        <button onClick={handleShare} className="article-detail-share">
          Share
        </button>
      </div>

      {/* Analysis Results */}
      <div className="article-detail-analysis">
        <h2>Analysis Results</h2>
        <div className="analysis-grid">
          <div className="analysis-item">
            <span className="analysis-label">Credibility Score</span>
            <span className={`analysis-value credibility-${credibility.color}`}>
              {article.credibility_score}%
            </span>
          </div>
          <div className="analysis-item">
            <span className="analysis-label">Sentiment</span>
            <span className={`analysis-value ${getSentimentClass()}`}>
              {article.sentiment}
            </span>
          </div>
          <div className="analysis-item">
            <span className="analysis-label">Category</span>
            <span className="analysis-value">{article.category}</span>
          </div>
          <div className="analysis-item">
            <span className="analysis-label">Source</span>
            <span className="analysis-value">{article.source}</span>
          </div>
          {article.timestamp && (
            <div className="analysis-item">
              <span className="analysis-label">Published</span>
              <span className="analysis-value">{article.timestamp}</span>
            </div>
          )}
          {article.is_breaking && (
            <div className="analysis-item">
              <span className="analysis-label">Status</span>
              <span className="analysis-value badge-breaking">Breaking News</span>
            </div>
          )}
        </div>
      </div>

      {/* Related Articles */}
      {relatedArticles.length > 0 && (
        <div className="article-detail-related">
          <h2>Related Articles</h2>
          {loadingRelated ? (
            <div className="related-articles-loading">
              <div className="loading-spinner-small" />
              <p>Loading related articles...</p>
            </div>
          ) : (
            <div className="related-articles-grid">
              {relatedArticles.map((relatedArticle) => (
                <NewsCard
                  key={relatedArticle.id}
                  {...relatedArticle}
                  onClick={handleRelatedArticleClick}
                />
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export default ArticleDetail
