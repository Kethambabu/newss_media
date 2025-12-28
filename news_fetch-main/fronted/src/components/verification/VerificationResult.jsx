import React from 'react'
import { VERIFICATION_VERDICTS } from '../../constants/verification'
import VerificationFactor from './VerificationFactor'
import VerificationSource from './VerificationSource'
import './VerificationResult.css'

/**
 * VerificationResult Component
 * Displays verification results with score, verdict, factors, and sources
 * 
 * @param {Object} props - Component props
 * @param {Object} props.result - VerificationResult object from backend
 * @param {boolean} [props.loading] - Loading state
 * @param {string} [props.error] - Error message
 */
function VerificationResult({ result, loading = false, error = null }) {
  if (loading) {
    return (
      <div className="verification-result-loading">
        <div className="loading-spinner-large" />
        <p className="loading-text">Verifying news article...</p>
        <p className="loading-hint">This may take up to 90 seconds</p>
      </div>
    )
  }

  if (error) {
    return (
      <div className="verification-result-error">
        <div className="error-icon-large">⚠️</div>
        <h3 className="error-title">Verification Failed</h3>
        <p className="error-message">{error}</p>
      </div>
    )
  }

  if (!result) {
    // Show placeholder when no result but not loading/error
    if (!loading && !error) {
      return (
        <div className="verification-result">
          <div className="verification-header">
            <div className="verification-score-section">
              <div className="score-label">Credibility Score</div>
              <div className="score-value score-low">%</div>
              <div className="score-bar">
                <div className="score-fill score-low" style={{ width: '0%' }} />
              </div>
            </div>
            <div className="verification-verdict verdict-unknown">
              <div className="verdict-icon">❓</div>
              <div className="verdict-label">Unknown</div>
              <div className="verdict-confidence">
                Confidence: <span className="confidence-low">%</span>
              </div>
            </div>
          </div>
          <div className="verification-summary">
            <h3 className="summary-title">Verification Summary</h3>
            <p className="summary-text">Enter a URL or text above to verify news credibility.</p>
          </div>
        </div>
      )
    }
    return null
  }

  // Validate result has required fields
  const score = typeof result.score === 'number' ? result.score : 0
  const confidence = typeof result.confidence === 'number' ? result.confidence : 0
  const verdict = result.verdict || 'suspicious'
  const summary = result.summary || 'No summary available'

  const getVerdictClass = () => {
    switch (verdict) {
      case VERIFICATION_VERDICTS.CREDIBLE:
        return 'verdict-credible'
      case VERIFICATION_VERDICTS.SUSPICIOUS:
        return 'verdict-suspicious'
      case VERIFICATION_VERDICTS.FAKE:
        return 'verdict-fake'
      default:
        return 'verdict-suspicious'
    }
  }

  const getVerdictIcon = () => {
    switch (verdict) {
      case VERIFICATION_VERDICTS.CREDIBLE:
        return '✅'
      case VERIFICATION_VERDICTS.SUSPICIOUS:
        return '⚠️'
      case VERIFICATION_VERDICTS.FAKE:
        return '❌'
      default:
        return '⚠️'
    }
  }

  const getVerdictLabel = () => {
    switch (verdict) {
      case VERIFICATION_VERDICTS.CREDIBLE:
        return 'Credible'
      case VERIFICATION_VERDICTS.SUSPICIOUS:
        return 'Suspicious'
      case VERIFICATION_VERDICTS.FAKE:
        return 'Fake'
      default:
        return 'Suspicious'
    }
  }

  const getScoreColor = (scoreValue) => {
    if (scoreValue >= 70) return 'high'
    if (scoreValue >= 40) return 'medium'
    return 'low'
  }

  const scoreColor = getScoreColor(score)
  const confidenceColor = getScoreColor(confidence)

  return (
    <div className="verification-result">
      {/* Header with Score and Verdict */}
      <div className="verification-header">
        <div className="verification-score-section">
          <div className="score-label">Credibility Score</div>
          <div className={`score-value score-${scoreColor}`}>
            {score}%
          </div>
          <div className="score-bar">
            <div
              className={`score-fill score-${scoreColor}`}
              style={{ width: `${score}%` }}
              role="progressbar"
              aria-valuenow={score}
              aria-valuemin={0}
              aria-valuemax={100}
              aria-label={`Credibility score: ${score}%`}
            />
          </div>
        </div>

        <div className={`verification-verdict ${getVerdictClass()}`}>
          <div className="verdict-icon">{getVerdictIcon()}</div>
          <div className="verdict-label">{getVerdictLabel()}</div>
          <div className="verdict-confidence">
            Confidence: <span className={`confidence-${confidenceColor}`}>{confidence}%</span>
          </div>
        </div>
      </div>

      {/* Summary */}
      <div className="verification-summary">
        <h3 className="summary-title">Verification Summary</h3>
        <p className="summary-text">{summary}</p>
      </div>

      {/* Verification Factors */}
      {result.factors && Array.isArray(result.factors) && result.factors.length > 0 && (
        <div className="verification-factors">
          <h3 className="factors-title">Verification Factors</h3>
          <div className="factors-list">
            {result.factors.map((factor, index) => (
              <VerificationFactor
                key={index}
                name={factor.name || 'Unknown Factor'}
                status={factor.status || 'warning'}
                detail={factor.detail || 'No details available'}
              />
            ))}
          </div>
        </div>
      )}

      {/* Cross-Reference Sources */}
      {result.sources && Array.isArray(result.sources) && result.sources.length > 0 && (
        <div className="verification-sources">
          <h3 className="sources-title">Cross-Reference Sources</h3>
          <div className="sources-list">
            {result.sources.map((source, index) => (
              <VerificationSource
                key={index}
                name={source.name || 'Unknown Source'}
                url={source.url || '#'}
                match={typeof source.match === 'number' ? source.match : 0}
              />
            ))}
          </div>
        </div>
      )}

      {/* No Sources Message */}
      {(!result.sources || !Array.isArray(result.sources) || result.sources.length === 0) && (
        <div className="verification-no-sources">
          <p>No cross-reference sources found for this verification.</p>
        </div>
      )}
    </div>
  )
}

export default VerificationResult

