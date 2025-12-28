import React, { useState } from 'react'
import { validateVerificationInput } from '../../utils/validators'
import './VerificationForm.css'

/**
 * VerificationForm Component
 * Form for submitting news verification requests (URL or text)
 * 
 * @param {Object} props - Component props
 * @param {Function} props.onSubmit - Callback when form is submitted (receives {type, content})
 * @param {boolean} [props.loading] - Loading state
 * @param {string} [props.error] - Error message to display
 */
function VerificationForm({ onSubmit, loading = false, error: externalError = null }) {
  const [inputType, setInputType] = useState('url') // 'url' or 'text'
  const [content, setContent] = useState('')
  const [error, setError] = useState(null)

  const handleTypeChange = (type) => {
    setInputType(type)
    setContent('')
    setError(null)
  }

  const handleContentChange = (e) => {
    setContent(e.target.value)
    setError(null) // Clear error when user types
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    setError(null)

    // Validate input
    const validation = validateVerificationInput({
      type: inputType,
      content: content.trim(),
    })

    if (!validation.isValid) {
      setError(validation.error)
      return
    }

    // Call onSubmit callback
    if (onSubmit) {
      onSubmit({
        type: inputType,
        content: content.trim(),
      })
    }
  }

  const displayError = externalError || error

  return (
    <div className="verification-form">
      <form onSubmit={handleSubmit} className="verification-form-container">
        {/* Input Type Toggle */}
        <div className="verification-type-toggle">
          <button
            type="button"
            className={`toggle-button ${inputType === 'url' ? 'active' : ''}`}
            onClick={() => handleTypeChange('url')}
            disabled={loading}
            aria-pressed={inputType === 'url'}
          >
            <span className="toggle-icon">🔗</span>
            <span>URL</span>
          </button>
          <button
            type="button"
            className={`toggle-button ${inputType === 'text' ? 'active' : ''}`}
            onClick={() => handleTypeChange('text')}
            disabled={loading}
            aria-pressed={inputType === 'text'}
          >
            <span className="toggle-icon">📝</span>
            <span>Text</span>
          </button>
        </div>

        {/* Input Field */}
        <div className="verification-input-wrapper">
          {inputType === 'url' ? (
            <input
              type="url"
              value={content}
              onChange={handleContentChange}
              placeholder="Enter article URL (e.g., https://example.com/news-article)"
              className="verification-input"
              disabled={loading}
              required
              aria-label="Article URL"
            />
          ) : (
            <textarea
              value={content}
              onChange={handleContentChange}
              placeholder="Paste or type the news article text to verify (minimum 10 characters)..."
              className="verification-textarea"
              rows={6}
              disabled={loading}
              required
              aria-label="Article text"
            />
          )}
        </div>

        {/* Character Count (for text) */}
        {inputType === 'text' && (
          <div className="verification-char-count">
            <span className={content.trim().length < 10 ? 'char-count-warning' : ''}>
              {content.trim().length} characters
            </span>
            {content.trim().length < 10 && (
              <span className="char-count-hint">(minimum 10 characters required)</span>
            )}
          </div>
        )}

        {/* Error Message */}
        {displayError && (
          <div className="verification-error" role="alert">
            <span className="error-icon">⚠️</span>
            <span>{displayError}</span>
          </div>
        )}

        {/* Submit Button */}
        <button
          type="submit"
          className="verification-submit-button"
          disabled={loading || !content.trim()}
        >
          {loading ? (
            <>
              <span className="submit-spinner">⟳</span>
              <span>Verifying...</span>
            </>
          ) : (
            <>
              <span className="submit-icon">✓</span>
              <span>Verify News</span>
            </>
          )}
        </button>

        {/* Info Message */}
        <div className="verification-info">
          <p className="info-text">
            {inputType === 'url' ? (
              <>
                <strong>URL Verification:</strong> We'll extract and analyze the article content from the provided URL.
                The verification process may take up to 90 seconds.
              </>
            ) : (
              <>
                <strong>Text Verification:</strong> Paste the news article text you want to verify.
                Our AI will analyze the content for credibility, fact-check claims, and verify sources.
              </>
            )}
          </p>
        </div>
      </form>
    </div>
  )
}

export default VerificationForm

