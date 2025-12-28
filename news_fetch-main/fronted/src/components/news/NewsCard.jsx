import React from 'react'
import { formatCredibilityScore } from '../../utils/formatters'
import { SENTIMENT_TYPES, BREAKING_NEWS_PRIORITY } from '../../constants/news'
import './NewsCard.css'

/**
 * NewsCard Component
 * Displays article information with credibility score, sentiment, and badges
 * 
 * @param {Object} props - Component props
 * @param {string} props.id - Article ID
 * @param {string} props.title - Article title
 * @param {string} props.source - News source
 * @param {string} props.category - Article category
 * @param {string} props.timestamp - Relative time (e.g., "2 min ago")
 * @param {number} props.credibility_score - Credibility score (0-100) - backend uses snake_case
 * @param {"positive"|"neutral"|"negative"} props.sentiment - Article sentiment
 * @param {"credible"|"suspicious"|"fake"} props.verdict - Fake news detection verdict
 * @param {"critical"|"high"|"medium"} [props.breaking_news_priority] - Breaking news priority
 * @param {boolean} [props.is_breaking] - Whether article is breaking news - backend uses snake_case
 * @param {boolean} [props.is_trending] - Whether article is trending - backend uses snake_case
 * @param {string} props.summary - Article summary
 * @param {string} [props.image_url] - Article image URL - backend uses snake_case
 * @param {string} [props.article_url] - Full article URL - backend uses snake_case
 * @param {Function} [props.onClick] - Click handler function
 */
function NewsCard({
  id,
  title,
  source,
  category,
  timestamp,
  credibility_score,
  sentiment,
  verdict,
  breaking_news_priority,
  is_breaking = false,
  is_trending = false,
  summary,
  image_url,
  article_url,
  onClick,
}) {
  const credibility = formatCredibilityScore(credibility_score || 0)
  const [imageError, setImageError] = React.useState(false)

  // Calculate verdict from credibility score if not provided
  const calculatedVerdict = verdict || (() => {
    const score = credibility_score || 0
    if (score >= 70) return 'credible'
    if (score >= 40) return 'suspicious'
    return 'fake'
  })()

  const handleClick = () => {
    if (onClick) {
      onClick(id)
    } else if (article_url) {
      window.open(article_url, '_blank', 'noopener,noreferrer')
    }
  }

  const getSentimentClass = () => {
    switch (sentiment) {
      case SENTIMENT_TYPES.POSITIVE:
        return 'sentiment-positive'
      case SENTIMENT_TYPES.NEGATIVE:
        return 'sentiment-negative'
      default:
        return 'sentiment-neutral'
    }
  }

  const getCredibilityClass = () => {
    return `credibility-${credibility.color}`
  }

  const getVerdictClass = () => {
    if (!calculatedVerdict) return 'verdict-unknown'
    switch (calculatedVerdict) {
      case 'credible':
        return 'verdict-credible'
      case 'suspicious':
        return 'verdict-suspicious'
      case 'fake':
        return 'verdict-fake'
      default:
        return 'verdict-unknown'
    }
  }

  const getVerdictLabel = () => {
    if (!calculatedVerdict) return 'Unknown'
    switch (calculatedVerdict) {
      case 'credible':
        return 'Credible'
      case 'suspicious':
        return 'Suspicious'
      case 'fake':
        return 'Fake News'
      default:
        return 'Unknown'
    }
  }

  const getVerdictIcon = () => {
    if (!calculatedVerdict) return '❓'
    switch (calculatedVerdict) {
      case 'credible':
        return '✓'
      case 'suspicious':
        return '⚠'
      case 'fake':
        return '✗'
      default:
        return '❓'
    }
  }

  const getBreakingPriorityClass = () => {
    if (!breaking_news_priority) return ''
    switch (breaking_news_priority) {
      case 'critical':
        return 'priority-critical'
      case 'high':
        return 'priority-high'
      case 'medium':
        return 'priority-medium'
      default:
        return ''
    }
  }

  const getBreakingPriorityLabel = () => {
    if (!breaking_news_priority) return ''
    return breaking_news_priority.charAt(0).toUpperCase() + breaking_news_priority.slice(1)
  }

  return (
    <div
      className={`news-card ${is_breaking ? 'breaking' : ''} ${is_trending ? 'trending' : ''}`}
      onClick={handleClick}
      role="button"
      tabIndex={0}
      onKeyDown={(e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault()
          handleClick()
        }
      }}
    >
      {/* Image Section */}
      {image_url && !imageError && (
        <div className="news-card-image">
          <img
            src={image_url}
            alt={title}
            onError={() => setImageError(true)}
            loading="lazy"
          />
        </div>
      )}

      {/* Content Section */}
      <div className="news-card-content">
        {/* Header with badges */}
        <div className="news-card-header">
          <div className="news-card-badges">
            {/* Fake News Detection Verdict */}
            {calculatedVerdict && (
              <span className={`badge badge-verdict ${getVerdictClass()}`} title={`Fake News Detection: ${getVerdictLabel()}`}>
                {getVerdictIcon()} {getVerdictLabel()}
              </span>
            )}
            
            {/* Breaking News with Priority */}
            {is_breaking && (
              <span className={`badge badge-breaking ${getBreakingPriorityClass()}`} title={`Breaking News - ${getBreakingPriorityLabel()} Priority`}>
                🔴 Breaking {breaking_news_priority && `(${getBreakingPriorityLabel()})`}
              </span>
            )}
            
            {/* Trending */}
            {is_trending && (
              <span className="badge badge-trending" title="Trending">
                🔥 Trending
              </span>
            )}
            
            {/* Sentiment Analysis */}
            <span className={`badge badge-sentiment ${getSentimentClass()}`} title="Sentiment Analysis">
              {sentiment}
            </span>
            
            {/* Category Classification */}
            <span className="badge badge-category" title="Article Category">
              {category}
            </span>
          </div>
          <div className="news-card-meta">
            <span className="news-card-source">{source}</span>
            <span className="news-card-timestamp">{timestamp}</span>
          </div>
        </div>

        {/* Title */}
        <h3 className="news-card-title">{title}</h3>

        {/* Summary */}
        <p className="news-card-summary">{summary}</p>

        {/* Footer with credibility score and verdict */}
        <div className="news-card-footer">
          <div className="credibility-indicator">
            <div className="credibility-header">
              <span className={`credibility-label ${getCredibilityClass()}`}>
                {credibility.label} Credibility
              </span>
              {calculatedVerdict && (
                <span className={`verdict-badge ${getVerdictClass()}`}>
                  {getVerdictIcon()} {getVerdictLabel()}
                </span>
              )}
            </div>
            <div className="credibility-bar-wrapper">
              <div className="credibility-bar">
                <div
                  className={`credibility-fill ${getCredibilityClass()}`}
                  style={{ width: `${credibility_score}%` }}
                  role="progressbar"
                  aria-valuenow={credibility_score}
                  aria-valuemin={0}
                  aria-valuemax={100}
                  aria-label={`Credibility score: ${credibility_score}%`}
                />
              </div>
              <span className="credibility-score">{credibility_score}%</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default NewsCard
