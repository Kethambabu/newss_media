import React from 'react'
import './VerificationSource.css'

/**
 * VerificationSource Component
 * Displays a cross-reference source with match score
 * 
 * @param {Object} props - Component props
 * @param {string} props.name - Source name
 * @param {string} props.url - Source URL
 * @param {number} props.match - Match score (0-100)
 */
function VerificationSource({ name, url, match }) {
  const getMatchColor = (score) => {
    if (score >= 70) return 'high'
    if (score >= 40) return 'medium'
    return 'low'
  }

  const matchColor = getMatchColor(match || 0)

  return (
    <div className="verification-source">
      <div className="source-header">
        <a
          href={url}
          target="_blank"
          rel="noopener noreferrer"
          className="source-name"
          aria-label={`Open source: ${name}`}
        >
          {name || 'Unknown Source'}
        </a>
        <span className={`source-match match-${matchColor}`}>
          {match || 0}% match
        </span>
      </div>
      <a
        href={url}
        target="_blank"
        rel="noopener noreferrer"
        className="source-url"
        aria-label={`Open URL: ${url}`}
      >
        {url || 'No URL available'}
      </a>
    </div>
  )
}

export default VerificationSource

