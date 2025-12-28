import React, { useEffect, useState } from 'react'
import { useAnalytics } from '../../contexts/AnalyticsContext'
import './StatsCards.css'

/**
 * StatsCards Component
 * Displays 4 stat cards with animated numbers and trend indicators
 * 
 * @param {Object} props - Component props
 * @param {boolean} [props.autoFetch=true] - Whether to automatically fetch stats
 */
function StatsCards({ autoFetch = true }) {
  const { stats, loading, error, fetchStats } = useAnalytics()
  const [animatedValues, setAnimatedValues] = useState({})

  useEffect(() => {
    if (autoFetch && stats.length === 0) {
      fetchStats()
    }
  }, [autoFetch, stats.length, fetchStats])

  // Animate numbers
  useEffect(() => {
    if (stats.length > 0) {
      stats.forEach((stat, index) => {
        const numericValue = parseInt(stat.value.replace(/,/g, ''), 10)
        if (isNaN(numericValue)) return

        let current = 0
        const increment = numericValue / 30
        const timer = setInterval(() => {
          current += increment
          if (current >= numericValue) {
            current = numericValue
            clearInterval(timer)
          }
          setAnimatedValues((prev) => ({
            ...prev,
            [index]: Math.floor(current).toLocaleString(),
          }))
        }, 30)

        return () => clearInterval(timer)
      })
    }
  }, [stats])

  if (loading && stats.length === 0) {
    return (
      <div className="stats-cards-loading">
        <div className="loading-spinner" />
        <p>Loading statistics...</p>
      </div>
    )
  }

  if (error && stats.length === 0) {
    return (
      <div className="stats-cards-error">
        <p>⚠️ {error}</p>
      </div>
    )
  }

  if (!stats || stats.length === 0) {
    return (
      <div className="stats-cards-empty">
        <p>No statistics available</p>
      </div>
    )
  }

  return (
    <div className="stats-cards">
      {stats.map((stat, index) => {
        const displayValue = animatedValues[index] || stat.value
        const isUp = stat.trend === 'up'
        const changeValue = stat.change

        return (
          <div key={index} className="stats-card">
            <div className="stats-card-header">
              <h3 className="stats-card-label">{stat.label}</h3>
              <div className={`stats-card-trend ${isUp ? 'trend-up' : 'trend-down'}`}>
                <span className="trend-icon">{isUp ? '↑' : '↓'}</span>
                <span className="trend-value">{changeValue}</span>
              </div>
            </div>
            <div className="stats-card-value">{displayValue}</div>
          </div>
        )
      })}
    </div>
  )
}

export default StatsCards

