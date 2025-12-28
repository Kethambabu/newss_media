import React, { useEffect } from 'react'
import { useAnalytics } from '../../contexts/AnalyticsContext'
import './CategoryDistribution.css'

/**
 * CategoryDistribution Component
 * Pie/donut chart showing category distribution
 * 
 * @param {Object} props - Component props
 * @param {boolean} [props.autoFetch=true] - Whether to automatically fetch data
 */
function CategoryDistribution({ autoFetch = true }) {
  const { categories, loading, error, fetchCategories } = useAnalytics()

  useEffect(() => {
    if (autoFetch && categories.length === 0) {
      fetchCategories()
    }
  }, [autoFetch, categories.length, fetchCategories])

  if (loading && categories.length === 0) {
    return (
      <div className="category-dist-loading">
        <div className="loading-spinner" />
        <p>Loading category data...</p>
      </div>
    )
  }

  if (error && categories.length === 0) {
    return (
      <div className="category-dist-error">
        <p>⚠️ {error}</p>
      </div>
    )
  }

  if (!categories || categories.length === 0) {
    return (
      <div className="category-dist-empty">
        <p>No category data available</p>
      </div>
    )
  }

  // Calculate total for percentage
  const total = categories.reduce((sum, cat) => sum + cat.value, 0)
  
  // Generate colors if not provided
  const colors = [
    '#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6',
    '#ec4899', '#06b6d4', '#84cc16', '#f97316', '#6366f1'
  ]

  // Calculate pie chart segments
  let currentAngle = -90 // Start from top
  const radius = 80
  const centerX = 100
  const centerY = 100
  const innerRadius = 50 // For donut chart

  const segments = categories.map((category, index) => {
    const percentage = total > 0 ? (category.value / total) * 100 : 0
    const angle = (percentage / 100) * 360
    
    const startAngle = currentAngle
    const endAngle = currentAngle + angle
    currentAngle = endAngle

    // Convert angles to radians
    const startRad = (startAngle * Math.PI) / 180
    const endRad = (endAngle * Math.PI) / 180

    // Calculate arc path
    const x1 = centerX + radius * Math.cos(startRad)
    const y1 = centerY + radius * Math.sin(startRad)
    const x2 = centerX + radius * Math.cos(endRad)
    const y2 = centerY + radius * Math.sin(endRad)

    const largeArc = angle > 180 ? 1 : 0

    // Outer arc
    const outerArc = `M ${centerX} ${centerY} L ${x1} ${y1} A ${radius} ${radius} 0 ${largeArc} 1 ${x2} ${y2} Z`
    
    // Inner arc (for donut)
    const innerX1 = centerX + innerRadius * Math.cos(startRad)
    const innerY1 = centerY + innerRadius * Math.sin(startRad)
    const innerX2 = centerX + innerRadius * Math.cos(endRad)
    const innerY2 = centerY + innerRadius * Math.sin(endRad)
    
    const innerArc = `M ${centerX} ${centerY} L ${innerX1} ${innerY1} A ${innerRadius} ${innerRadius} 0 ${largeArc} 1 ${innerX2} ${innerY2} Z`
    
    // Full donut path
    const path = `M ${x1} ${y1} A ${radius} ${radius} 0 ${largeArc} 1 ${x2} ${y2} L ${innerX2} ${innerY2} A ${innerRadius} ${innerRadius} 0 ${largeArc} 0 ${innerX1} ${innerY1} Z`

    const color = category.color || colors[index % colors.length]
    const labelAngle = (startAngle + endAngle) / 2
    const labelRadius = (radius + innerRadius) / 2
    const labelX = centerX + labelRadius * Math.cos((labelAngle * Math.PI) / 180)
    const labelY = centerY + labelRadius * Math.sin((labelAngle * Math.PI) / 180)

    return {
      path,
      color,
      percentage,
      name: category.name,
      value: category.value,
      labelX,
      labelY,
      labelAngle,
    }
  })

  return (
    <div className="category-distribution">
      <div className="category-dist-header">
        <h3 className="category-dist-title">Category Distribution</h3>
      </div>
      
      <div className="category-dist-content">
        <div className="category-chart-container">
          <svg viewBox="0 0 200 200" className="category-chart-svg">
            {segments.map((segment, index) => (
              <g key={index}>
                <path
                  d={segment.path}
                  fill={segment.color}
                  className="category-segment"
                  style={{ opacity: 0.8 }}
                />
                {segment.percentage > 5 && (
                  <text
                    x={segment.labelX}
                    y={segment.labelY}
                    fontSize="10"
                    fill="#fff"
                    fontWeight="600"
                    textAnchor="middle"
                    dominantBaseline="middle"
                  >
                    {segment.percentage.toFixed(0)}%
                  </text>
                )}
              </g>
            ))}
          </svg>
        </div>
        
        <div className="category-legend">
          {categories.map((category, index) => {
            const color = category.color || colors[index % colors.length]
            const percentage = total > 0 ? ((category.value / total) * 100).toFixed(1) : 0
            
            return (
              <div key={index} className="legend-item">
                <div className="legend-color" style={{ backgroundColor: color }}></div>
                <div className="legend-info">
                  <span className="legend-name">{category.name}</span>
                  <span className="legend-percentage">{percentage}%</span>
                </div>
              </div>
            )
          })}
        </div>
      </div>
    </div>
  )
}

export default CategoryDistribution

