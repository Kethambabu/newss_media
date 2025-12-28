import React, { useState, useEffect, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import { newsService } from '../../services/news'
import { BREAKING_NEWS_PRIORITY } from '../../constants/news'
import './BreakingNewsAlert.css'

/**
 * BreakingNewsAlert Component
 * Toast/notification for new breaking news with auto-dismiss
 * 
 * @param {Object} props - Component props
 * @param {Object} props.news - Breaking news object
 * @param {Function} [props.onDismiss] - Callback when alert is dismissed
 * @param {Function} [props.onClick] - Callback when alert is clicked
 * @param {number} [props.autoDismissTimeout=10000] - Auto-dismiss timeout in milliseconds (default: 10s)
 * @param {boolean} [props.playSound=true] - Whether to play sound notification
 */
function BreakingNewsAlert({
  news,
  onDismiss,
  onClick,
  autoDismissTimeout = 10000,
  playSound = true,
}) {
  const navigate = useNavigate()
  const [isVisible, setIsVisible] = useState(true)
  const [isExiting, setIsExiting] = useState(false)
  const timerRef = useRef(null)
  const audioRef = useRef(null)

  useEffect(() => {
    // Play sound notification if enabled
    if (playSound && isVisible) {
      try {
        // Create audio context for notification sound
        const audioContext = new (window.AudioContext || window.webkitAudioContext)()
        const oscillator = audioContext.createOscillator()
        const gainNode = audioContext.createGain()

        oscillator.connect(gainNode)
        gainNode.connect(audioContext.destination)

        // Create a simple beep sound
        oscillator.frequency.value = 800
        oscillator.type = 'sine'
        gainNode.gain.setValueAtTime(0.3, audioContext.currentTime)
        gainNode.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + 0.3)

        oscillator.start(audioContext.currentTime)
        oscillator.stop(audioContext.currentTime + 0.3)

        audioRef.current = { audioContext, oscillator, gainNode }
      } catch (err) {
        console.warn('Could not play sound notification:', err)
      }
    }

    // Auto-dismiss timer
    if (autoDismissTimeout > 0) {
      timerRef.current = setTimeout(() => {
        handleDismiss()
      }, autoDismissTimeout)
    }

    return () => {
      if (timerRef.current) {
        clearTimeout(timerRef.current)
      }
      if (audioRef.current) {
        try {
          audioRef.current.oscillator.stop()
          audioRef.current.audioContext.close()
        } catch (err) {
          // Ignore cleanup errors
        }
      }
    }
  }, [autoDismissTimeout, playSound, isVisible])

  const handleDismiss = () => {
    setIsExiting(true)
    setTimeout(() => {
      setIsVisible(false)
      if (onDismiss) {
        onDismiss(news.id)
      }
    }, 300) // Animation duration
  }

  const handleClick = () => {
    if (onClick) {
      onClick(news)
      return
    }

    // Default: Try to navigate to article
    // Since breaking news doesn't have article_id, search for it
    newsService
      .search(news.title, { limit: 5 })
      .then((results) => {
        const match = results.find(
          (article) =>
            article.is_breaking &&
            (article.title.toLowerCase() === news.title.toLowerCase() ||
              article.title.toLowerCase().includes(news.title.toLowerCase().substring(0, 30)))
        )
        if (match) {
          navigate(`/article/${match.id}`)
        } else if (results.length > 0) {
          navigate(`/article/${results[0].id}`)
        } else {
          navigate('/news')
        }
      })
      .catch(() => {
        navigate('/news')
      })

    handleDismiss()
  }

  if (!isVisible) {
    return null
  }

  const getPriorityClass = () => {
    switch (news.priority) {
      case BREAKING_NEWS_PRIORITY.CRITICAL:
        return 'priority-critical'
      case BREAKING_NEWS_PRIORITY.HIGH:
        return 'priority-high'
      default:
        return 'priority-medium'
    }
  }

  const getPriorityIcon = () => {
    switch (news.priority) {
      case BREAKING_NEWS_PRIORITY.CRITICAL:
        return '🚨'
      case BREAKING_NEWS_PRIORITY.HIGH:
        return '⚠️'
      default:
        return '📢'
    }
  }

  return (
    <div
      className={`breaking-news-alert ${getPriorityClass()} ${isExiting ? 'exiting' : ''}`}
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
      <div className="breaking-news-alert-content">
        <div className="breaking-news-alert-icon">{getPriorityIcon()}</div>
        <div className="breaking-news-alert-text">
          <div className="breaking-news-alert-label">BREAKING NEWS</div>
          <div className="breaking-news-alert-title">{news.title}</div>
          <div className="breaking-news-alert-meta">
            {news.source} • {news.time}
          </div>
        </div>
      </div>
      <button
        className="breaking-news-alert-dismiss"
        onClick={(e) => {
          e.stopPropagation()
          handleDismiss()
        }}
        aria-label="Dismiss"
      >
        ×
      </button>
    </div>
  )
}

export default BreakingNewsAlert

