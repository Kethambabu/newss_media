import React, { useState, useEffect, useRef } from 'react'
import { newsService } from '../../services/news'
import BreakingNewsAlert from './BreakingNewsAlert'
import './BreakingNewsAlertManager.css'

/**
 * BreakingNewsAlertManager Component
 * Manages multiple breaking news alerts/toasts
 * Monitors for new breaking news and displays alerts
 * 
 * @param {Object} props - Component props
 * @param {number} [props.checkInterval=30000] - Check interval in milliseconds (default: 30s)
 * @param {number} [props.autoDismissTimeout=10000] - Auto-dismiss timeout in milliseconds (default: 10s)
 * @param {boolean} [props.playSound=true] - Whether to play sound notifications
 * @param {number} [props.maxAlerts=3] - Maximum number of alerts to show simultaneously
 */
function BreakingNewsAlertManager({
  checkInterval = 30000,
  autoDismissTimeout = 10000,
  playSound = true,
  maxAlerts = 3,
}) {
  const [alerts, setAlerts] = useState([])
  const [seenIds, setSeenIds] = useState(new Set())
  const lastCheckRef = useRef(null)

  const checkForNewBreakingNews = async () => {
    try {
      const data = await newsService.getLatestBreaking({ limit: 5 })
      const newsList = Array.isArray(data) ? data : []

      if (newsList.length === 0) {
        return
      }

      // Filter out already seen news
      const newNews = newsList.filter((news) => !seenIds.has(news.id))

      if (newNews.length > 0) {
        // Add new alerts (limit to maxAlerts)
        setAlerts((prev) => {
          const combined = [...newNews, ...prev]
          // Sort by priority and time
          const priorityOrder = { critical: 3, high: 2, medium: 1 }
          combined.sort((a, b) => {
            const priorityDiff = (priorityOrder[b.priority] || 0) - (priorityOrder[a.priority] || 0)
            if (priorityDiff !== 0) return priorityDiff
            return b.id - a.id
          })
          // Limit to maxAlerts
          return combined.slice(0, maxAlerts)
        })

        // Mark as seen
        setSeenIds((prev) => {
          const updated = new Set(prev)
          newNews.forEach((news) => updated.add(news.id))
          return updated
        })
      }

      lastCheckRef.current = new Date()
    } catch (err) {
      console.error('Error checking for breaking news:', err)
      // Fail silently - don't show error to user
    }
  }

  useEffect(() => {
    // Initial check
    checkForNewBreakingNews()

    // Set up interval
    const interval = setInterval(checkForNewBreakingNews, checkInterval)

    return () => clearInterval(interval)
  }, [checkInterval, maxAlerts])

  const handleDismiss = (id) => {
    setAlerts((prev) => prev.filter((alert) => alert.id !== id))
  }

  const handleClick = (news) => {
    // Alert will handle navigation
    handleDismiss(news.id)
  }

  if (alerts.length === 0) {
    return null
  }

  return (
    <div className="breaking-news-alert-manager">
      {alerts.map((news, index) => (
        <div
          key={news.id}
          className="breaking-news-alert-wrapper"
          style={{
            top: `${20 + index * 180}px`, // Stack alerts vertically
          }}
        >
          <BreakingNewsAlert
            news={news}
            onDismiss={handleDismiss}
            onClick={handleClick}
            autoDismissTimeout={autoDismissTimeout}
            playSound={playSound && index === 0} // Only play sound for first alert
          />
        </div>
      ))}
    </div>
  )
}

export default BreakingNewsAlertManager

