import React, { useEffect } from 'react'
import { useAnalytics } from '../contexts/AnalyticsContext'
import {
  StatsCards,
  TrendChart,
  CategoryDistribution,
  SentimentAnalysis,
  TrendingTopics,
} from '../components/analytics'
import NewsFeed from '../components/news/NewsFeed'
import './Dashboard.css'

function Dashboard() {
  const { fetchAll, lastUpdated } = useAnalytics()

  useEffect(() => {
    // Fetch all analytics data on mount
    fetchAll()
  }, [fetchAll])

  return (
    <div className="dashboard">
      <div className="dashboard-header">
        <h2>Dashboard</h2>
        <p>Welcome to the News & Media Intelligence Platform</p>
        {lastUpdated && (
          <p className="dashboard-updated">
            Last updated: {new Date(lastUpdated).toLocaleTimeString()}
          </p>
        )}
      </div>
      
      <div className="dashboard-content">
        {/* Statistics Cards */}
        <div className="dashboard-section">
          <StatsCards />
        </div>

        {/* Charts Row */}
        <div className="dashboard-charts-row">
          <div className="dashboard-chart-item">
            <TrendChart />
          </div>
          <div className="dashboard-chart-item">
            <CategoryDistribution />
          </div>
        </div>

        {/* Sentiment and Trends Row */}
        <div className="dashboard-charts-row">
          <div className="dashboard-chart-item">
            <SentimentAnalysis />
          </div>
          <div className="dashboard-chart-item">
            <TrendingTopics />
          </div>
        </div>

        {/* Latest News Feed */}
        <div className="dashboard-section">
          <h3 className="dashboard-section-title">Latest News Feed</h3>
          <NewsFeed itemsPerPage={12} />
        </div>
      </div>
    </div>
  )
}

export default Dashboard
