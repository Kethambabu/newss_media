/**
 * Verification-related data structures
 * @fileoverview Data structures for news verification
 * These match the backend Pydantic schemas exactly
 */

/**
 * Verification request matching backend VerificationRequest schema
 * @typedef {Object} VerificationRequest
 * @property {"url"|"text"} type - Input type: "url" or "text"
 * @property {string} content - URL string or text content to verify (min 1 character)
 * 
 * @example
 * // URL verification
 * { type: "url", content: "https://example.com/news-article" }
 * 
 * @example
 * // Text verification
 * { type: "text", content: "Breaking news: Major event occurred..." }
 */

/**
 * Verification factor matching backend VerificationFactor schema
 * @typedef {Object} VerificationFactor
 * @property {string} name - Factor name (min 1 character, e.g., "Source Reputation")
 * @property {"pass"|"warning"|"fail"} status - Factor status
 * @property {string} detail - Detailed explanation of the factor (min 1 character)
 */

/**
 * Cross-reference source matching backend VerificationSource schema
 * @typedef {Object} VerificationSource
 * @property {string} name - Source name (min 1 character)
 * @property {string} url - Source URL (must start with http:// or https://)
 * @property {number} match - Match score (0-100, integer)
 */

/**
 * Verification result matching backend VerificationResult schema
 * @typedef {Object} VerificationResult
 * @property {number} score - Overall credibility score (0-100, integer)
 * @property {"credible"|"suspicious"|"fake"} verdict - Verification verdict
 * @property {number} confidence - Confidence level (0-100, integer)
 * @property {VerificationFactor[]} factors - Analysis factors (min 1 item)
 * @property {VerificationSource[]} sources - Cross-reference sources (default: empty array)
 * @property {string} summary - Summary of verification analysis (min 1 character)
 */

/**
 * Verification verdicts
 * @type {Object}
 */
export const VERIFICATION_VERDICTS = {
  CREDIBLE: 'credible',
  SUSPICIOUS: 'suspicious',
  FAKE: 'fake',
}

/**
 * Verification factor statuses
 * @type {Object}
 */
export const FACTOR_STATUS = {
  PASS: 'pass',
  WARNING: 'warning',
  FAIL: 'fail',
}
