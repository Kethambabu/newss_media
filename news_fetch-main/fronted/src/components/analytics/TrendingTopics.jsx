import React, { useEffect } from 'react'
import { useAnalytics } from '../../contexts/AnalyticsContext'
import { SENTIMENT_TYPES } from '../../constants/analytics'
import './TrendingTopics.css'

/**
 * TrendingTopics Component
 * List of trending topics with mention counts and sentiment
 * 
 * @param {Object} props - Component props
 * @param {boolean} [props.autoFetch=true] - Whether to automatically fetch data
 * @param {Function} [props.onTopicClick] - Callback when topic is clicked (for filtering)
 */
function TrendingTopics({ autoFetch = true, onTopicClick }) {
  const { trends, loading, error, fetchTrends } = useAnalytics()

  useEffect(() => {
    if (autoFetch && trends.length === 0) {
      fetchTrends()
    }
  }, [autoFetch, trends.length, fetchTrends])

  if (loading && trends.length === 0) {
    return (
      <div className="trending-topics-loading">
        <div className="loading-spinner" />
        <p>Loading trending topics...</p>
      </div>
    )
  }

  if (error && trends.length === 0) {
    return (
      <div className="trending-topics-error">
        <p>⚠️ {error}</p>
      </div>
    )
  }

  if (!trends || trends.length === 0) {
    return (
      <div className="trending-topics-empty">
        <p>No trending topics available</p>
      </div>
    )
  }

  const handleTopicClick = (topic) => {
    if (onTopicClick) {
      onTopicClick(topic.name)
    }
  }

  const getSentimentClass = (sentiment) => {
    switch (sentiment) {
      case SENTIMENT_TYPES.POSITIVE:
        return 'sentiment-positive'
      case SENTIMENT_TYPES.NEGATIVE:
        return 'sentiment-negative'
      default:
        return 'sentiment-neutral'
    }
  }

  const getSentimentIcon = (sentiment) => {
    switch (sentiment) {
      case SENTIMENT_TYPES.POSITIVE:
        return '😊'
      case SENTIMENT_TYPES.NEGATIVE:
        return '😟'
      default:
        return '😐'
    }
  }

  return (
    <div className="trending-topics">
      <div className="trending-topics-header">
        <h3 className="trending-topics-title">Trending Topics</h3>
      </div>
      
      <div className="trending-topics-list">
        {trends.map((topic) => {
          const isUp = topic.change.startsWith('+')
          const isHot = topic.is_hot || topic.isHot || false
          
          return (
            <div
              key={topic.id}
              className={`trending-topic-item ${isHot ? 'hot' : ''} ${onTopicClick ? 'clickable' : ''}`}
              onClick={() => handleTopicClick(topic)}
            >
              <div className="topic-main">
                <div className="topic-name-row">
                  <span className="topic-name">{topic.name}</span>
                  {isHot && <span className="hot-badge">🔥 Hot</span>}
                </div>
                
                <div className="topic-meta">
                  <span className="topic-mentions">
                    {topic.mentions.toLocaleString()} mentions
                  </span>
                  <div className={`topic-sentiment ${getSentimentClass(topic.sentiment)}`}>
                    <span className="sentiment-icon">{getSentimentIcon(topic.sentiment)}</span>
                    <span className="sentiment-label">{topic.sentiment}</span>
                  </div>
                </div>
              </div>
              
              <div className={`topic-change ${isUp ? 'change-up' : 'change-down'}`}>
                <span className="change-icon">{isUp ? '↑' : '↓'}</span>
                <span className="change-value">{topic.change}</span>
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}

export default TrendingTopics

