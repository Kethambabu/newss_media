import React from 'react'
import { FACTOR_STATUS } from '../../constants/verification'
import './VerificationFactor.css'

/**
 * VerificationFactor Component
 * Displays a single verification factor with status indicator
 * 
 * @param {Object} props - Component props
 * @param {string} props.name - Factor name
 * @param {"pass"|"warning"|"fail"} props.status - Factor status
 * @param {string} props.detail - Factor details/explanation
 */
function VerificationFactor({ name, status, detail }) {
  const getStatusClass = () => {
    switch (status) {
      case FACTOR_STATUS.PASS:
        return 'factor-pass'
      case FACTOR_STATUS.WARNING:
        return 'factor-warning'
      case FACTOR_STATUS.FAIL:
        return 'factor-fail'
      default:
        return 'factor-unknown'
    }
  }

  const getStatusIcon = () => {
    switch (status) {
      case FACTOR_STATUS.PASS:
        return '✓'
      case FACTOR_STATUS.WARNING:
        return '⚠'
      case FACTOR_STATUS.FAIL:
        return '✗'
      default:
        return '?'
    }
  }

  return (
    <div className="verification-factor">
      <div className={`factor-status ${getStatusClass()}`}>
        <span className="factor-status-icon">{getStatusIcon()}</span>
        <span className="factor-status-label">{status ? status.toUpperCase() : 'UNKNOWN'}</span>
      </div>
      <div className="factor-content">
        <div className="factor-name">{name || 'Unknown Factor'}</div>
        <div className="factor-detail">{detail || 'No details available'}</div>
      </div>
    </div>
  )
}

export default VerificationFactor

