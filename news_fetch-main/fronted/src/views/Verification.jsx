import React, { useState } from 'react'
import { VerificationForm, VerificationResult } from '../components/verification'
import { verificationService } from '../services/verification'
import { getErrorMessage, isTimeoutError } from '../services/api'
import './Verification.css'

function Verification() {
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const handleSubmit = async (request) => {
    setLoading(true)
    setError(null)
    setResult(null)

    try {
      console.log('Verification request:', request)
      const verificationResult = await verificationService.verifyNews(request)
      console.log('Verification result received:', verificationResult)
      
      // Validate result structure
      if (!verificationResult) {
        throw new Error('No result received from server')
      }
      
      // Ensure all required fields are present
      if (typeof verificationResult.score !== 'number' || 
          !verificationResult.verdict || 
          typeof verificationResult.confidence !== 'number' ||
          !verificationResult.summary) {
        console.warn('Incomplete verification result:', verificationResult)
        throw new Error('Incomplete verification result received from server')
      }
      
      setResult(verificationResult)
    } catch (err) {
      const errorMessage = getErrorMessage(err, 'Verification failed')
      setError(errorMessage)
      console.error('Error verifying news:', err)
      setResult(null)
    } finally {
      setLoading(false)
    }
  }

  const handleReset = () => {
    setResult(null)
    setError(null)
    setLoading(false)
  }

  return (
    <div className="verification-page">
      <div className="page-header">
        <h2>Verify News</h2>
        <p>Verify the credibility of news articles using AI-powered fact-checking</p>
      </div>
      
      <div className="verification-content">
        {!result && !loading && (
          <VerificationForm
            onSubmit={handleSubmit}
            loading={loading}
            error={error}
          />
        )}

        {(loading || result || error) && (
          <div className="verification-result-wrapper">
            <VerificationResult
              result={result}
              loading={loading}
              error={error}
            />
            
            {result && !loading && (
              <div className="verification-actions">
                <button
                  onClick={handleReset}
                  className="verification-reset-button"
                >
                  Verify Another Article
                </button>
              </div>
            )}

            {error && !loading && (
              <div className="verification-actions">
                <button
                  onClick={handleReset}
                  className="verification-reset-button"
                >
                  Try Again
                </button>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}

export default Verification
