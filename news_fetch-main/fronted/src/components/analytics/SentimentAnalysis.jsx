import React, { useEffect } from 'react'
import { useAnalytics } from '../../contexts/AnalyticsContext'
import { SENTIMENT_TYPES } from '../../constants/analytics'
import './SentimentAnalysis.css'

/**
 * SentimentAnalysis Component
 * Overall sentiment breakdown and sentiment by topic
 * 
 * @param {Object} props - Component props
 * @param {boolean} [props.autoFetch=true] - Whether to automatically fetch data
 */
function SentimentAnalysis({ autoFetch = true }) {
  const { sentiment, loading, error, fetchSentiment } = useAnalytics()

  useEffect(() => {
    if (autoFetch && !sentiment) {
      fetchSentiment()
    }
  }, [autoFetch, sentiment, fetchSentiment])

  if (loading && !sentiment) {
    return (
      <div className="sentiment-analysis-loading">
        <div className="loading-spinner" />
        <p>Loading sentiment data...</p>
      </div>
    )
  }

  if (error && !sentiment) {
    return (
      <div className="sentiment-analysis-error">
        <p>⚠️ {error}</p>
      </div>
    )
  }

  if (!sentiment || !sentiment.overall) {
    return (
      <div className="sentiment-analysis-empty">
        <p>No sentiment data available</p>
      </div>
    )
  }

  const { overall, topics = [] } = sentiment
  const total = overall.positive + overall.neutral + overall.negative

  return (
    <div className="sentiment-analysis">
      <div className="sentiment-header">
        <h3 className="sentiment-title">Sentiment Analysis</h3>
        <div className={`sentiment-trend ${overall.trend === 'up' ? 'trend-up' : 'trend-down'}`}>
          <span className="trend-icon">{overall.trend === 'up' ? '↑' : '↓'}</span>
          <span className="trend-value">{overall.change}</span>
        </div>
      </div>

      {/* Overall Sentiment */}
      <div className="sentiment-overall">
        <h4 className="sentiment-section-title">Overall Sentiment</h4>
        <div className="sentiment-bars">
          <div className="sentiment-bar-item">
            <div className="sentiment-bar-label">
              <span>Positive</span>
              <span className="sentiment-bar-value">{overall.positive}%</span>
            </div>
            <div className="sentiment-bar">
              <div
                className="sentiment-bar-fill positive"
                style={{ width: `${overall.positive}%` }}
              />
            </div>
          </div>
          
          <div className="sentiment-bar-item">
            <div className="sentiment-bar-label">
              <span>Neutral</span>
              <span className="sentiment-bar-value">{overall.neutral}%</span>
            </div>
            <div className="sentiment-bar">
              <div
                className="sentiment-bar-fill neutral"
                style={{ width: `${overall.neutral}%` }}
              />
            </div>
          </div>
          
          <div className="sentiment-bar-item">
            <div className="sentiment-bar-label">
              <span>Negative</span>
              <span className="sentiment-bar-value">{overall.negative}%</span>
            </div>
            <div className="sentiment-bar">
              <div
                className="sentiment-bar-fill negative"
                style={{ width: `${overall.negative}%` }}
              />
            </div>
          </div>
        </div>
      </div>

      {/* Sentiment by Topic */}
      {topics && topics.length > 0 && (
        <div className="sentiment-topics">
          <h4 className="sentiment-section-title">Sentiment by Topic</h4>
          <div className="sentiment-topics-list">
            {topics.map((topic, index) => {
              const topicTotal = topic.positive + topic.neutral + topic.negative
              return (
                <div key={index} className="sentiment-topic-item">
                  <div className="topic-name">{topic.topic}</div>
                  <div className="topic-bars">
                    <div
                      className="topic-bar-segment positive"
                      style={{
                        width: `${topicTotal > 0 ? (topic.positive / topicTotal) * 100 : 0}%`,
                      }}
                      title={`Positive: ${topic.positive}`}
                    />
                    <div
                      className="topic-bar-segment neutral"
                      style={{
                        width: `${topicTotal > 0 ? (topic.neutral / topicTotal) * 100 : 0}%`,
                      }}
                      title={`Neutral: ${topic.neutral}`}
                    />
                    <div
                      className="topic-bar-segment negative"
                      style={{
                        width: `${topicTotal > 0 ? (topic.negative / topicTotal) * 100 : 0}%`,
                      }}
                      title={`Negative: ${topic.negative}`}
                    />
                  </div>
                  <div className="topic-stats">
                    <span className="topic-stat positive">+{topic.positive}</span>
                    <span className="topic-stat neutral">~{topic.neutral}</span>
                    <span className="topic-stat negative">-{topic.negative}</span>
                  </div>
                </div>
              )
            })}
          </div>
        </div>
      )}
    </div>
  )
}

export default SentimentAnalysis

