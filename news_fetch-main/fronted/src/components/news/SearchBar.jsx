import React, { useState, useRef, useEffect, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { newsService } from '../../services/news'
import { getErrorMessage } from '../../services/api'
import './SearchBar.css'

/**
 * SearchBar Component
 * Search input field with suggestions and recent searches
 * 
 * @param {Object} props - Component props
 * @param {Function} [props.onSearch] - Callback when search is performed (receives results array)
 * @param {Function} [props.onResultClick] - Callback when search result is clicked
 * @param {string} [props.placeholder] - Placeholder text
 */
function SearchBar({
  onSearch,
  onResultClick,
  placeholder = 'Search news articles...',
}) {
  const navigate = useNavigate()
  const [query, setQuery] = useState('')
  const [results, setResults] = useState([])
  const [suggestions, setSuggestions] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [showResults, setShowResults] = useState(false)
  const [showSuggestions, setShowSuggestions] = useState(false)
  const [recentSearches, setRecentSearches] = useState([])
  const [selectedIndex, setSelectedIndex] = useState(-1)
  const searchRef = useRef(null)
  const resultsRef = useRef(null)
  const inputRef = useRef(null)
  const debounceTimerRef = useRef(null)

  // Load recent searches from localStorage
  useEffect(() => {
    const stored = localStorage.getItem('recentSearches')
    if (stored) {
      try {
        setRecentSearches(JSON.parse(stored))
      } catch (err) {
        console.error('Error loading recent searches:', err)
      }
    }
  }, [])

  // Save recent searches to localStorage
  const saveRecentSearch = (searchQuery) => {
    if (!searchQuery.trim()) return

    const updated = [
      searchQuery,
      ...recentSearches.filter((s) => s !== searchQuery),
    ].slice(0, 5) // Keep only last 5

    setRecentSearches(updated)
    localStorage.setItem('recentSearches', JSON.stringify(updated))
  }

  // Handle search
  const handleSearch = async (searchQuery = query) => {
    if (!searchQuery.trim()) {
      setResults([])
      setShowResults(false)
      return
    }

    setLoading(true)
    setError(null)

    try {
      const data = await newsService.search(searchQuery, { limit: 10 })
      setResults(data || [])
      setShowResults(true)
      saveRecentSearch(searchQuery)

      if (onSearch) {
        onSearch(data || [])
      }
    } catch (err) {
      const errorMessage = getErrorMessage(err, 'Search failed')
      setError(errorMessage)
      setResults([])
      console.error('Error searching:', err)
    } finally {
      setLoading(false)
    }
  }

  // Generate search suggestions from recent searches and popular terms
  const generateSuggestions = useCallback((inputValue) => {
    if (!inputValue.trim()) {
      setSuggestions([])
      return
    }

    const lowerInput = inputValue.toLowerCase()
    const suggestionsList = []

    // Add matching recent searches
    recentSearches.forEach((search) => {
      if (search.toLowerCase().includes(lowerInput) && search.toLowerCase() !== lowerInput) {
        suggestionsList.push({ type: 'recent', text: search })
      }
    })

    // Add common search suggestions (can be enhanced with backend suggestions)
    const commonTerms = [
      'technology',
      'politics',
      'business',
      'health',
      'science',
      'sports',
      'entertainment',
    ]

    commonTerms.forEach((term) => {
      if (term.includes(lowerInput) && !suggestionsList.find((s) => s.text === term)) {
        suggestionsList.push({ type: 'suggestion', text: term })
      }
    })

    setSuggestions(suggestionsList.slice(0, 5))
    setShowSuggestions(suggestionsList.length > 0)
  }, [recentSearches])

  // Handle input change
  const handleInputChange = (e) => {
    const value = e.target.value
    setQuery(value)
    setSelectedIndex(-1)

    // Clear previous debounce timer
    if (debounceTimerRef.current) {
      clearTimeout(debounceTimerRef.current)
    }

    if (value.trim()) {
      // Show suggestions while typing
      generateSuggestions(value)

      // Debounce search
      debounceTimerRef.current = setTimeout(() => {
        handleSearch(value)
      }, 300)
    } else {
      setResults([])
      setSuggestions([])
      setShowResults(false)
      setShowSuggestions(false)
    }
  }

  // Handle form submit
  const handleSubmit = (e) => {
    e.preventDefault()
    if (query.trim()) {
      handleSearch(query)
    }
  }

  // Handle result click
  const handleResultClick = (article) => {
    setShowResults(false)
    setShowSuggestions(false)
    if (onResultClick) {
      onResultClick(article)
    } else {
      // Default: navigate to article detail
      navigate(`/article/${article.id}`)
    }
  }

  // Handle suggestion click
  const handleSuggestionClick = (suggestion) => {
    setQuery(suggestion.text)
    setShowSuggestions(false)
    handleSearch(suggestion.text)
    inputRef.current?.focus()
  }

  // Handle keyboard navigation
  const handleKeyDown = (e) => {
    const allItems = [...suggestions, ...results]
    const maxIndex = allItems.length - 1

    switch (e.key) {
      case 'ArrowDown':
        e.preventDefault()
        setSelectedIndex((prev) => (prev < maxIndex ? prev + 1 : prev))
        setShowResults(true)
        setShowSuggestions(true)
        break
      case 'ArrowUp':
        e.preventDefault()
        setSelectedIndex((prev) => (prev > 0 ? prev - 1 : -1))
        break
      case 'Enter':
        e.preventDefault()
        if (selectedIndex >= 0 && selectedIndex < suggestions.length) {
          handleSuggestionClick(suggestions[selectedIndex])
        } else if (selectedIndex >= suggestions.length && selectedIndex < allItems.length) {
          handleResultClick(results[selectedIndex - suggestions.length])
        } else if (query.trim()) {
          handleSearch(query)
        }
        break
      case 'Escape':
        setShowResults(false)
        setShowSuggestions(false)
        setSelectedIndex(-1)
        inputRef.current?.blur()
        break
      default:
        break
    }
  }

  // Handle recent search click
  const handleRecentSearchClick = (searchQuery) => {
    setQuery(searchQuery)
    setShowSuggestions(false)
    handleSearch(searchQuery)
    inputRef.current?.focus()
  }

  // Highlight search terms in text
  const highlightSearchTerm = (text, searchTerm) => {
    if (!searchTerm || !text) return text

    const parts = searchTerm.trim().split(/\s+/)
    let highlightedText = text

    parts.forEach((part) => {
      if (part.length > 0) {
        const regex = new RegExp(`(${part})`, 'gi')
        highlightedText = highlightedText.replace(
          regex,
          '<mark>$1</mark>'
        )
      }
    })

    return <span dangerouslySetInnerHTML={{ __html: highlightedText }} />
  }

  // Close results when clicking outside
  useEffect(() => {
    const handleClickOutside = (event) => {
      if (
        searchRef.current &&
        !searchRef.current.contains(event.target) &&
        resultsRef.current &&
        !resultsRef.current.contains(event.target)
      ) {
        setShowResults(false)
        setShowSuggestions(false)
        setSelectedIndex(-1)
      }
    }

    document.addEventListener('mousedown', handleClickOutside)
    return () => document.removeEventListener('mousedown', handleClickOutside)
  }, [])

  // Cleanup debounce timer on unmount
  useEffect(() => {
    return () => {
      if (debounceTimerRef.current) {
        clearTimeout(debounceTimerRef.current)
      }
    }
  }, [])

  return (
    <div className="search-bar-container" ref={searchRef}>
      <form onSubmit={handleSubmit} className="search-bar-form">
        <div className="search-bar-input-wrapper">
          <input
            ref={inputRef}
            type="text"
            value={query}
            onChange={handleInputChange}
            onKeyDown={handleKeyDown}
            onFocus={() => {
              if (query.trim()) {
                setShowResults(true)
              } else if (recentSearches.length > 0) {
                setShowSuggestions(true)
              }
            }}
            placeholder={placeholder}
            className="search-bar-input"
            autoComplete="off"
            aria-label="Search news articles"
            aria-expanded={showResults || showSuggestions}
            aria-haspopup="listbox"
          />
          <button
            type="submit"
            className="search-bar-button"
            disabled={loading}
            aria-label="Search"
          >
            {loading ? (
              <span className="search-spinner">⟳</span>
            ) : (
              <span>🔍</span>
            )}
          </button>
        </div>
      </form>

      {/* Search Suggestions */}
      {showSuggestions && suggestions.length > 0 && (
        <div className="search-suggestions" ref={resultsRef}>
          <div className="search-suggestions-header">
            <span>Suggestions</span>
          </div>
          <div className="search-suggestions-list">
            {suggestions.map((suggestion, index) => (
              <div
                key={`${suggestion.type}-${index}`}
                className={`search-suggestion-item ${
                  selectedIndex === index ? 'selected' : ''
                }`}
                onClick={() => handleSuggestionClick(suggestion)}
                role="option"
                aria-selected={selectedIndex === index}
              >
                <span className="suggestion-icon">
                  {suggestion.type === 'recent' ? '🕒' : '💡'}
                </span>
                <span className="suggestion-text">{suggestion.text}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Search Results */}
      {showResults && (results.length > 0 || error || query.trim()) && (
        <div className="search-results" ref={resultsRef}>
          {error && (
            <div className="search-error">
              <p>{error}</p>
            </div>
          )}

          {results.length > 0 && (
            <div className="search-results-list">
              <div className="search-results-header">
                <span>Search Results ({results.length})</span>
              </div>
              {results.map((article, index) => {
                const resultIndex = suggestions.length + index
                return (
                  <div
                    key={article.id}
                    className={`search-result-item ${
                      selectedIndex === resultIndex ? 'selected' : ''
                    }`}
                    onClick={() => handleResultClick(article)}
                    role="option"
                    aria-selected={selectedIndex === resultIndex}
                    tabIndex={0}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter' || e.key === ' ') {
                        e.preventDefault()
                        handleResultClick(article)
                      }
                    }}
                  >
                    <div className="search-result-title">
                      {highlightSearchTerm(article.title, query)}
                    </div>
                    <div className="search-result-meta">
                      <span>{article.source}</span>
                      <span>•</span>
                      <span>{article.category}</span>
                      <span>•</span>
                      <span>{article.timestamp}</span>
                      {article.is_breaking && (
                        <>
                          <span>•</span>
                          <span className="badge-breaking-small">Breaking</span>
                        </>
                      )}
                    </div>
                    {article.summary && (
                      <div className="search-result-summary">
                        {highlightSearchTerm(article.summary, query)}
                      </div>
                    )}
                  </div>
                )
              })}
            </div>
          )}

          {results.length === 0 && !loading && query.trim() && !error && (
            <div className="search-no-results">
              <p>No results found for "{query}"</p>
            </div>
          )}

          {/* Recent Searches */}
          {recentSearches.length > 0 && results.length === 0 && !query.trim() && !showSuggestions && (
            <div className="recent-searches">
              <div className="recent-searches-header">
                <span>Recent Searches</span>
                <button
                  onClick={() => {
                    setRecentSearches([])
                    localStorage.removeItem('recentSearches')
                  }}
                  className="clear-recent-button"
                  aria-label="Clear recent searches"
                >
                  Clear
                </button>
              </div>
              <div className="recent-searches-list">
                {recentSearches.map((search, index) => (
                  <button
                    key={index}
                    onClick={() => handleRecentSearchClick(search)}
                    className="recent-search-item"
                    aria-label={`Search for ${search}`}
                  >
                    <span className="recent-search-icon">🕒</span>
                    {search}
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export default SearchBar
