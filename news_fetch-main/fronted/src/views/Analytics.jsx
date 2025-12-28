import React, { useEffect } from 'react'
import { useAnalytics } from '../contexts/AnalyticsContext'
import {
  StatsCards,
  TrendChart,
  CategoryDistribution,
  SentimentAnalysis,
  TrendingTopics,
} from '../components/analytics'
import './Analytics.css'

function Analytics() {
  const {
    stats,
    trends,
    sentiment,
    categories,
    trendChart,
    loading,
    error,
    lastUpdated,
    fetchAll,
  } = useAnalytics()

  useEffect(() => {
    fetchAll()
  }, [fetchAll])

  return (
    <div className="analytics-page">
      <div className="analytics-header">
        <h2>Analytics Dashboard</h2>
        <p>Comprehensive insights into news trends, sentiment, and credibility</p>
        {lastUpdated && (
          <div className="analytics-updated">
            Last updated: {new Date(lastUpdated).toLocaleString()}
          </div>
        )}
      </div>

      <div className="analytics-content">
        <StatsCards stats={stats} loading={loading} error={error} />

        <div className="analytics-charts-row">
          <div className="analytics-chart-item">
            <TrendChart data={trendChart} loading={loading} error={error} />
          </div>
          <div className="analytics-chart-item">
            <CategoryDistribution
              categories={categories}
              loading={loading}
              error={error}
            />
          </div>
        </div>

        <div className="analytics-charts-row">
          <div className="analytics-chart-item">
            <SentimentAnalysis sentiment={sentiment} loading={loading} error={error} />
          </div>
          <div className="analytics-chart-item">
            <TrendingTopics topics={trends} loading={loading} error={error} />
          </div>
        </div>
      </div>
    </div>
  )
}

export default Analytics

