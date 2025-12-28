import React, { useEffect } from 'react'
import { useAnalytics } from '../../contexts/AnalyticsContext'
import './TrendChart.css'

/**
 * TrendChart Component
 * Line chart showing trends over time (credible, fake, neutral)
 * 
 * @param {Object} props - Component props
 * @param {boolean} [props.autoFetch=true] - Whether to automatically fetch data
 */
function TrendChart({ autoFetch = true }) {
  const { trendChart, loading, error, fetchTrendChart } = useAnalytics()

  useEffect(() => {
    if (autoFetch && trendChart.length === 0) {
      fetchTrendChart()
    }
  }, [autoFetch, trendChart.length, fetchTrendChart])

  if (loading && trendChart.length === 0) {
    return (
      <div className="trend-chart-loading">
        <div className="loading-spinner" />
        <p>Loading trend data...</p>
      </div>
    )
  }

  if (error && trendChart.length === 0) {
    return (
      <div className="trend-chart-error">
        <p>⚠️ {error}</p>
      </div>
    )
  }

  if (!trendChart || trendChart.length === 0) {
    return (
      <div className="trend-chart-empty">
        <p>No trend data available</p>
      </div>
    )
  }

  // Calculate max value for scaling
  const maxValue = Math.max(
    ...trendChart.map((point) => Math.max(point.credible, point.fake, point.neutral)),
    100
  )

  // Calculate chart dimensions
  const chartHeight = 200
  const chartWidth = 100
  const padding = 20

  // Generate path for credible line
  const generatePath = (key) => {
    if (trendChart.length === 0) return ''
    
    const points = trendChart.map((point, index) => {
      const x = padding + (index * (chartWidth - padding * 2)) / (trendChart.length - 1 || 1)
      const y = chartHeight - padding - (point[key] / maxValue) * (chartHeight - padding * 2)
      return `${x},${y}`
    })
    
    return `M ${points.join(' L ')}`
  }

  // Generate area path
  const generateAreaPath = (key) => {
    if (trendChart.length === 0) return ''
    
    const linePath = generatePath(key)
    const firstPoint = trendChart[0]
    const lastPoint = trendChart[trendChart.length - 1]
    const firstX = padding
    const lastX = chartWidth - padding
    const bottomY = chartHeight - padding
    
    return `${linePath} L ${lastX},${bottomY} L ${firstX},${bottomY} Z`
  }

  return (
    <div className="trend-chart">
      <div className="trend-chart-header">
        <h3 className="trend-chart-title">Trend Analysis</h3>
        <div className="trend-chart-legend">
          <div className="legend-item">
            <span className="legend-color credible"></span>
            <span>Credible</span>
          </div>
          <div className="legend-item">
            <span className="legend-color fake"></span>
            <span>Fake</span>
          </div>
          <div className="legend-item">
            <span className="legend-color neutral"></span>
            <span>Neutral</span>
          </div>
        </div>
      </div>
      
      <div className="trend-chart-container">
        <svg
          viewBox={`0 0 ${chartWidth} ${chartHeight}`}
          className="trend-chart-svg"
          preserveAspectRatio="none"
        >
          {/* Grid lines */}
          {[0, 25, 50, 75, 100].map((percent) => {
            const y = chartHeight - padding - (percent / 100) * (chartHeight - padding * 2)
            return (
              <g key={percent}>
                <line
                  x1={padding}
                  y1={y}
                  x2={chartWidth - padding}
                  y2={y}
                  stroke="#e5e7eb"
                  strokeWidth="0.5"
                  strokeDasharray="2,2"
                />
                <text
                  x={padding - 5}
                  y={y + 3}
                  fontSize="8"
                  fill="#6b7280"
                  textAnchor="end"
                >
                  {Math.round((maxValue * percent) / 100)}
                </text>
              </g>
            )
          })}

          {/* Area fills */}
          <path
            d={generateAreaPath('credible')}
            fill="url(#gradient-credible)"
            opacity="0.3"
          />
          <path
            d={generateAreaPath('fake')}
            fill="url(#gradient-fake)"
            opacity="0.3"
          />
          <path
            d={generateAreaPath('neutral')}
            fill="url(#gradient-neutral)"
            opacity="0.3"
          />

          {/* Gradients */}
          <defs>
            <linearGradient id="gradient-credible" x1="0%" y1="0%" x2="0%" y2="100%">
              <stop offset="0%" stopColor="#10b981" stopOpacity="0.5" />
              <stop offset="100%" stopColor="#10b981" stopOpacity="0" />
            </linearGradient>
            <linearGradient id="gradient-fake" x1="0%" y1="0%" x2="0%" y2="100%">
              <stop offset="0%" stopColor="#ef4444" stopOpacity="0.5" />
              <stop offset="100%" stopColor="#ef4444" stopOpacity="0" />
            </linearGradient>
            <linearGradient id="gradient-neutral" x1="0%" y1="0%" x2="0%" y2="100%">
              <stop offset="0%" stopColor="#6b7280" stopOpacity="0.5" />
              <stop offset="100%" stopColor="#6b7280" stopOpacity="0" />
            </linearGradient>
          </defs>

          {/* Lines */}
          <path
            d={generatePath('credible')}
            fill="none"
            stroke="#10b981"
            strokeWidth="2"
            className="trend-line credible"
          />
          <path
            d={generatePath('fake')}
            fill="none"
            stroke="#ef4444"
            strokeWidth="2"
            className="trend-line fake"
          />
          <path
            d={generatePath('neutral')}
            fill="none"
            stroke="#6b7280"
            strokeWidth="2"
            className="trend-line neutral"
          />

          {/* Data points */}
          {trendChart.map((point, index) => {
            const x = padding + (index * (chartWidth - padding * 2)) / (trendChart.length - 1 || 1)
            return (
              <g key={index}>
                <circle
                  cx={x}
                  cy={chartHeight - padding - (point.credible / maxValue) * (chartHeight - padding * 2)}
                  r="2"
                  fill="#10b981"
                />
                <circle
                  cx={x}
                  cy={chartHeight - padding - (point.fake / maxValue) * (chartHeight - padding * 2)}
                  r="2"
                  fill="#ef4444"
                />
                <circle
                  cx={x}
                  cy={chartHeight - padding - (point.neutral / maxValue) * (chartHeight - padding * 2)}
                  r="2"
                  fill="#6b7280"
                />
              </g>
            )
          })}
        </svg>
        
        {/* X-axis labels */}
        <div className="trend-chart-xaxis">
          {trendChart.map((point, index) => (
            <span key={index} className="xaxis-label">
              {point.time}
            </span>
          ))}
        </div>
      </div>
    </div>
  )
}

export default TrendChart

